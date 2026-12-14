"""Exercise the seven Premium courses with temporary fictional data and an existing Groq budget."""
import argparse
from contextlib import contextmanager
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from time import monotonic, sleep, time
from unittest.mock import patch

from fastapi.testclient import TestClient

from backend.app import groq_meter, groq_pool, learning, premium, settings
from backend.app.db import transaction
from backend.app.main import app
from backend.app.math_engine import Candidate, correct

ORIGIN = "http://localhost:8022"
INTENTS = ("hint", "explain", "another", "example", "steps")
CONCEPTS = {"G01": "1.5", "M01": "1.4", "N01": "1.7", "N02": "1.1", "N03": "1.0", "N04": "1.0", "N05": "1.1"}
LANGUAGES = ("fr", "en", "ar")
ROW_FIELDS = "status,reason,accepted,rejected,input_tokens,output_tokens,total_tokens"


class Audit:
    def __init__(self, budget, max_wait):
        self.budget = budget
        self.deadline = monotonic() + max_wait
        self.rows = []
        self.admit = groq_meter.admit
        self.request = groq_pool.request_json

    def wait_for_window(self, estimate=0):
        while True:
            with transaction(path=self.budget) as db:
                reason = groq_meter.block_reason(db, time(), estimate)
            if reason is None:
                return
            if reason in {"daily_requests", "daily_tokens"} or monotonic() >= self.deadline:
                raise groq_meter.BudgetExhausted(reason)
            sleep(2)

    @contextmanager
    def scenario(self, course, feature):
        row = {"course": course, "feature": feature, "requests": []}

        def admit(name, estimate):
            self.wait_for_window(estimate)
            ticket, path = self.admit(name, estimate)
            row["requests"].append({"ticket": ticket, "started": monotonic()})
            return ticket, path

        def request(*args, **kwargs):
            before = len(row["requests"])
            try:
                return self.request(*args, **kwargs)
            finally:
                if len(row["requests"]) > before:
                    event = row["requests"][-1]
                    event["elapsed_ms"] = round((monotonic() - event.pop("started")) * 1000)

        try:
            with patch.object(groq_meter, "admit", admit), patch.object(groq_pool, "request_json", request):
                yield row
        except groq_meter.BudgetExhausted as exc:
            row["blocked"] = str(exc)
        except (AssertionError, KeyError, ValueError) as exc:
            row["scenario_failure"] = type(exc).__name__
        finally:
            with transaction(path=self.budget) as db:
                for event in row["requests"]:
                    measured = db.execute(
                        "SELECT " + ROW_FIELDS + " FROM groq_usage WHERE id=?", (event.pop("ticket"),)
                    ).fetchone()
                    event.update(dict(measured))
            self.rows.append(row)
            print(json.dumps(row, separators=(",", ":")), flush=True)


def api(client, method, path, **body):
    response = client.request(method, "/api/v1" + path, json=body if body else None)
    if not response.is_success:
        raise ValueError("unexpected status")
    return response.json()


def wrong_value(exercise):
    if exercise["answer_type"] == "choice":
        return next(choice["id"] for choice in exercise["choices"] if choice["id"] != exercise["answer"])
    return next(value for value in ("0", "1", "2") if not correct(exercise, value))


def guided(client, course, path, reply, row):
    def active_question():
        with transaction() as db:
            row = db.execute("SELECT payload FROM tutor_dialogues WHERE scope=?", (course + "/guide",)).fetchone()
        state = json.loads(row[0])["question"]
        return state["points"][state["index"]]["question"]

    def answer(response):
        return api(client, "POST", path + "/answer", phase="guide",
                   exercise_id=reply["question"]["exercise_id"], response=response)

    question = active_question()
    wrong = answer(wrong_value(question))
    assert not wrong["correct"] and wrong["turn"]["guided"]["step"] == reply["guided"]["step"]
    correct_steps = 0
    while not reply["guided"]["done"]:
        assert "answer" not in reply["question"]
        outcome = answer(active_question()["answer"])
        assert outcome["correct"] and outcome["turn"]["guided"]["step"] == reply["guided"]["step"] + 1
        reply = outcome["turn"]
        correct_steps += 1
    row.update(wrong_preserved=True, completed_steps=correct_steps)


def assess(client, user, course, locale, audit):
    lesson = api(client, "GET", f"/courses/{course}/pedagogy/1")
    for concept in lesson["required"]:
        _, _, practice = premium.card(course, concept)
        api(client, "POST", f"/courses/{course}/pedagogy/{concept}/check",
            response=premium.stable_exercise(practice, 1)["answer"])
    with transaction(write=True) as db:
        learning.check_preparation(db, user, course, 1, "course")
        session = learning.start(db, user, course, 1, "course", locale)
        state = learning.load(db, user, session["session_id"])
    path = "/learning/sessions/" + session["session_id"]
    first = state["queue"][0]["exercise"]
    wrong = wrong_value(first)
    body = {"exercise_id": first["exercise_id"], "response": wrong}
    with audit.scenario(course, "diagnostic_remediation") as row:
        row["assessment_generated"] = sum(slot["exercise"]["source"] == "groq_validated" for slot in state["queue"])
        initial = api(client, "POST", path + "/attempts", **body, client_attempt_id="fictional-answer-1")
        assert not initial["correct"]
        coach = api(client, "POST", path + "/coach", exercise_id=first["exercise_id"], kind="explain")
        row["source"] = coach["source"]
        second = api(client, "POST", path + "/attempts", **body, client_attempt_id="fictional-answer-2")
        diagnosis = second["diagnosis"]
        if diagnosis is None:
            # Some skills require a third error. Use the same skill's later exercise when present.
            for slot in state["queue"][1:]:
                public = api(client, "GET", path + "/next")["exercise"]
                exemplar = slot["exercise"]
                value = exemplar["answer"] if exemplar["skill_id"] != first["skill_id"] else wrong_value(exemplar)
                result = api(client, "POST", path + "/attempts", exercise_id=public["exercise_id"], response=value,
                             client_attempt_id="fictional-continuation-" + exemplar["exercise_id"])
                diagnosis = result["diagnosis"]
                if diagnosis:
                    break
                if result["next_action"] == "retry":
                    api(client, "POST", path + "/attempts", exercise_id=public["exercise_id"], response=exemplar["answer"],
                        client_attempt_id="fictional-correction-" + exemplar["exercise_id"])
        assert diagnosis is not None and "correct_id" not in diagnosis
        assert len({option["label"][locale] for option in diagnosis["choices"]}) == len(diagnosis["choices"])
        remedial = api(client, "POST", path + "/diagnosis", diagnosis_id=diagnosis["diagnosis_id"], choice_id="unknown")
        following = api(client, "GET", path + "/next")["exercise"]
        assert remedial["remediation"] and following["exercise_id"] != first["exercise_id"]
        assert following["skill_id"] == first["skill_id"]
        row.update(diagnostic=diagnosis.get("source") or "local", remediation=remedial.get("source") or "local")


def campaign(audit, courses, features):
    for index, course in enumerate(courses):
        locale = LANGUAGES[index % len(LANGUAGES)]
        with TestClient(app, base_url=ORIGIN, headers={"Origin": ORIGIN}) as client:
            user = api(client, "POST", "/auth/guest")["user_id"]
            if "exercise_generation" in features:
                with audit.scenario(course, "exercise_generation") as row:
                    plan = learning.plan_for(course, 1, "course")
                    row["stored"] = groq_pool.refresh(course, 1, "course", locale, plan, cooldown=0)
                    with transaction() as db:
                        proposals = db.execute("SELECT payload,hash FROM pool WHERE course=? AND provenance='groq_validated'",
                                               (course,)).fetchall()
                    assert len(proposals) == len({value["hash"] for value in proposals}) == row["stored"]
                    assert all(premium.covered(Candidate.model_validate_json(value["payload"]), 1) for value in proposals)
                    row["source"] = "groq_validated" if row["stored"] else "local"
            path = f"/courses/{course}/companion"
            strategies, examples = set(), set()
            for intent in INTENTS:
                if intent not in features:
                    continue
                with audit.scenario(course, intent) as row:
                    reply = api(client, "POST", path, phase="guide", concept_id=CONCEPTS[course], locale=locale, intent=intent)
                    assert reply["hint"][locale] and reply["source"] in {"groq_validated", "local"}
                    row["source"] = reply["source"]
                    strategies.add(reply["strategy"])
                    if intent in {"explain", "steps"}:
                        guided(client, course, path, reply, row)
                    if intent in {"another", "example"}:
                        assert reply["example"]["question"][locale] not in examples
                        examples.add(reply["example"]["question"][locale])
                    row["distinct_methods_so_far"] = len(strategies)
            if "diagnostic_remediation" in features:
                assess(client, user, course, locale, audit)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--budget-db", type=Path, required=True)
    parser.add_argument("--report", type=Path, required=True)
    parser.add_argument("--max-wait", type=int, default=900)
    parser.add_argument("--course", action="append", choices=sorted(premium.COURSE_IDS))
    feature_choices = ("exercise_generation", *INTENTS, "diagnostic_remediation")
    parser.add_argument("--feature", action="append", choices=feature_choices)
    args = parser.parse_args()
    if settings.DATABASE_URL:
        parser.error("This audit uses a SQLite budget and a disposable SQLite database.")
    if (settings.MODE != "adult_demo" or not settings.GROQ_ALLOWED or not settings.PACK3_DEMO
            or settings.GROQ_MODEL != "openai/gpt-oss-20b" or not args.budget_db.is_file()):
        parser.error("Use the adult demo with the existing shared budget, configured model, and seven demo courses.")
    settings.ORIGINS.add(ORIGIN)
    settings.GROQ_BUDGET_DB = str(args.budget_db.resolve())
    audit = Audit(settings.GROQ_BUDGET_DB, args.max_wait)
    root = settings.ROOT / ".cache"
    root.mkdir(exist_ok=True)
    try:
        with TemporaryDirectory(prefix="groq-v022-", dir=root) as temporary:
            settings.DB_PATH = Path(temporary) / "fictional.sqlite3"
            campaign(audit, args.course or sorted(premium.COURSE_IDS), args.feature or feature_choices)
    finally:
        args.report.write_text(json.dumps(audit.rows, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
