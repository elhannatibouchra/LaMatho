import json
import re
import sqlite3
import time
from collections import Counter

import httpx
import pytest
from fastapi.testclient import TestClient
from groq import APITimeoutError, RateLimitError
from jsonschema import Draft202012Validator

from backend.app import coach_context, content, dialogue, groq_meter, groq_pool, learning, premium, premium_tutor, settings, shared_curriculum, tutor
from backend.app.db import SCHEMA, initialize, transaction
from backend.app.main import COOKIE, PASSWORDS, app
from backend.app.math_engine import Candidate, FIGURES, PAIRS, SKILLS, hash_candidate, is_square, local_candidate, normalize_response, render
from backend.app.number_words import spell_integer

PREFIX = "/api/v1"
ORIGIN = "http://127.0.0.1:8000"
CONTRACT = json.loads((settings.ROOT / "lamatho_pack6/contracts/openapi.json").read_text(encoding="utf-8"))
MATH_DIGITS = re.compile(r"[\u0660-\u0669\u06f0-\u06f9]")


@pytest.fixture
def client(tmp_path, monkeypatch):
    monkeypatch.setattr(settings, "DB_PATH", tmp_path / "test.sqlite3")
    monkeypatch.setattr(settings, "GROQ_BUDGET_DB", None)
    monkeypatch.setattr(settings, "MODE", "local_demo")
    monkeypatch.setattr(settings, "GROQ_ALLOWED", False)
    with TestClient(app, headers={"Origin": ORIGIN}) as browser:
        assert browser.post(PREFIX + "/auth/guest").status_code == 201
        yield browser


def api(client, method, path, schema=None, status=200, **kwargs):
    response = client.request(method, PREFIX + path, **kwargs)
    assert response.status_code == status, response.text
    value = response.json()
    assert not MATH_DIGITS.search(response.text)
    assert response.headers["Cache-Control"] == "no-store"
    if schema:
        definitions = json.loads(json.dumps(CONTRACT["components"]))
        public = definitions["schemas"]["PublicExercise"]
        public["properties"]["visuals"] = {"type": "object"}
        public["properties"]["interaction"] = {"type": "object"}
        definitions["schemas"]["PublicDiagnosis"]["properties"].update({
            "source": {"enum": ["groq_validated", "local"]}, "visuals": {"type": "object"},
        })
        definitions["schemas"]["DiagnosisResult"]["properties"].update(
            {"source": {"enum": ["groq_validated", "local"]}, "example": {"type": "object"}}
        )
        definitions["schemas"]["Finish"]["properties"]["coach_summary"] = {"type": "object"}
        definitions["schemas"]["Finish"]["properties"]["assessment"] = {"type": "object"}
        definitions["schemas"]["Feedback"]["properties"]["encouragement"] = {"type": "object"}
        avatar = definitions["schemas"]["Avatar"]
        for key in ("eyes", "expression", "companion"):
            avatar["properties"][key] = {"type": "string"}
        Draft202012Validator({"$ref": "#/components/schemas/" + schema, "components": definitions}).validate(value)
    return value


def begin(client, course, level=1, bonus=False, locale="ar"):
    if course in premium.COURSE_IDS:
        prep_level = 3 if bonus else level
        preparation = api(client, "GET", f"/courses/{course}/pedagogy/{prep_level}")
        need = preparation["bonus_required" if bonus else "required"]
        for concept in need:
            _, _, practice = premium.card(course, concept)
            value = premium.stable_exercise(practice, prep_level)["answer"]
            assert api(client, "POST", f"/courses/{course}/pedagogy/{concept}/check", json={"response": value})["correct"]
    path = "/bonus/" + course + "/start" if bonus else "/learning/sessions"
    body = {"locale": locale}
    if not bonus:
        body |= {"course_id": course, "level": level}
    session = api(client, "POST", path, "Session", status=201, json=body)
    return "/learning/sessions/" + session["session_id"]


def test_native_adult_demo_keeps_local_accounts_and_provider_access_separate(tmp_path, monkeypatch):
    local_db, adult_db = (tmp_path / name for name in ("local.sqlite3", "adult.sqlite3"))
    adult = {"pseudonym": "LaMathoDemo", "password": "fictional-adult-password"}
    ordinary = {"pseudonym": "CompteFictif", "password": "fictional-ordinary-password"}
    for name, value in {
        "DB_PATH": local_db, "ADULT_DB": adult_db, "GROQ_BUDGET_DB": adult_db,
        "ADULT_USER_ID": "allowed-adult", "ADULT_LOGIN": adult["pseudonym"].casefold(),
        "MODE": "adult_demo", "GROQ_CONFIGURED": True, "GROQ_ALLOWED": True,
    }.items():
        monkeypatch.setattr(settings, name, value)
    calls = []
    monkeypatch.setattr(groq_pool, "structured_call", lambda *params: calls.append(params[0]) or
                        {"selection": "a", "support": "step"})
    activity = {"phase": "guide", "intent": "example", "locale": "fr", "concept_id": "1.0", "frame": {"step": 0}}
    endpoint = "/courses/N01/companion"
    fake_headers = {"X-Adult-Demo": "1", "X-User-ID": "allowed-adult"}
    with TestClient(app, headers={"Origin": ORIGIN}) as browser:
        with transaction(write=True, path=adult_db) as db:
            db.execute("INSERT INTO users(id,pseudonym,normalized,password) VALUES (?,?,?,?)",
                       ("allowed-adult", adult["pseudonym"], settings.ADULT_LOGIN, PASSWORDS.hash(adult["password"])))
            db.execute("INSERT INTO journeys(user_id,step) VALUES (?,0)", ("allowed-adult",))
        assert api(browser, "GET", "/health") == {"status": "ok", "mode": "local_demo", "groq_configured": False}
        api(browser, "POST", endpoint, status=401, json=activity, headers=fake_headers)
        visitor = api(browser, "POST", "/auth/guest", status=201)
        assert visitor["guest"]
        assert api(browser, "POST", endpoint, json=activity, headers=fake_headers)["source"] == "local"
        api(browser, "POST", "/auth/register", status=409, json=adult)
        player = api(browser, "POST", "/auth/register", status=201, json=ordinary)
        assert player["user_id"] == visitor["user_id"]
        assert api(browser, "POST", endpoint, json=activity)["source"] == "local"
        assert api(browser, "GET", "/health")["mode"] == "local_demo"
        assert calls == []
        with pytest.raises(groq_meter.BudgetExhausted, match="adult_session_required"):
            groq_meter.admit("companion_dialogue", 200)
        assert api(browser, "POST", "/auth/login", json=adult)["user_id"] == "allowed-adult"
        adult_token = browser.cookies.get(COOKIE)
        assert api(browser, "GET", "/health")["mode"] == "adult_demo"
        assert api(browser, "POST", endpoint, json=activity)["source"] == "groq_validated"
        assert calls == ["companion_dialogue"]
        assert api(browser, "POST", "/auth/login", json=ordinary)["user_id"] == player["user_id"]
        assert api(browser, "POST", endpoint, json=activity)["source"] == "local"
        api(browser, "POST", endpoint, status=401, json=activity, headers={"Cookie": f"{COOKIE}={adult_token}"})
        with transaction(path=local_db) as db:
            assert db.execute("SELECT id FROM users").fetchone()[0] == player["user_id"]
        with transaction(path=adult_db) as db:
            assert db.execute("SELECT id FROM users").fetchone()[0] == "allowed-adult"
            assert db.execute("SELECT count(*) FROM auth_sessions").fetchone()[0] == 0


def test_shared_authoring_is_independent_of_guest_and_native_account(tmp_path, monkeypatch):
    for name, value in {
        "DB_PATH": tmp_path / "players.sqlite3", "GROQ_BUDGET_DB": tmp_path / "meter.sqlite3",
        "MODE": "local_demo", "SHARED_GROQ": True, "SHARED_GROQ_ENABLED": False,
    }.items():
        monkeypatch.setattr(settings, name, value)
    calls = []

    def simulated(name, schema, instructions, payload, tokens):
        assert settings.groq_allowed()
        assert name == "curriculum_support"
        assert payload == {"topics": {"N01": content.COURSES["N01"]["title"]["en"]}}
        result = {"N01": {"support": "model", "example": "balanced"}}
        Draft202012Validator(schema).validate(result)
        calls.append(name)
        return result

    monkeypatch.setattr(groq_pool, "structured_call", simulated)
    endpoint = "/courses/N01/companion"
    body = {"phase": "guide", "intent": "example", "locale": "ar", "concept_id": "1.0", "frame": {"step": 0}}
    with TestClient(app, headers={"Origin": ORIGIN}) as browser:
        monkeypatch.setattr(settings, "SHARED_GROQ_ENABLED", True)
        assert api(browser, "POST", "/auth/guest", status=201)["guest"]
        assert api(browser, "POST", endpoint, json=body)["source"] == "local"
        assert calls == []
        with pytest.raises(groq_meter.BudgetExhausted, match="shared_authoring_only"):
            groq_meter.admit("curriculum_support", 200)
        with settings.shared_authoring():
            with pytest.raises(groq_meter.BudgetExhausted, match="shared_authoring_only"):
                groq_meter.admit("tutor_plan", 200)
            shared_curriculum.author_world("N", ("N01",), int(time.time()))
            shared_curriculum.author_world("N", ("N01",), int(time.time()))
        assert api(browser, "POST", endpoint, json=body)["source"] == "groq_validated"
        account = {"pseudonym": "FictionalLearner", "password": "fictional-account-password"}
        api(browser, "POST", "/auth/register", status=201, json=account)
        api(browser, "POST", "/auth/logout")
        assert not api(browser, "POST", "/auth/login", json=account)["guest"]
        assert api(browser, "POST", endpoint, json=body | {"locale": "en"})["source"] == "groq_validated"
        api(browser, "POST", endpoint, json=body | {"transcript": "fictional private text"}, status=422)
        assert dialogue.select_strategy({"course": "N01", "errors": [3]}, ["local-method"], [object()]) == (
            "local-method", 0, "local", "model")
        assert calls == ["curriculum_support"]


def state(path):
    with transaction() as db:
        row = db.execute("SELECT payload FROM lessons WHERE id=?", (path.split("/")[-1],)).fetchone()
        return json.loads(row[0])


def submit(client, path, public, value, client_id, status=200):
    return api(client, "POST", path + "/attempts", "Feedback" if status == 200 else "Error", status=status, json={
        "exercise_id": public["exercise_id"], "client_attempt_id": str(client_id), "response": value,
    })


def solve(client, path):
    for index, item in enumerate(state(path)["queue"]):
        current = api(client, "GET", path + "/next", "Next")
        private = item["exercise"]
        public = current["exercise"]
        assert not {"answer", "params", "hint", "explanation", "content_hash"} & public.keys()
        assert current == api(client, "GET", path + "/next")
        answer = private["answer"]
        if not public["choices"]:
            answer = answer.translate(str.maketrans("0123456789", "۰۱۲۳۴۵۶۷۸۹"))
        feedback = submit(client, path, public, answer, index)
        assert feedback["correct"] and feedback["explanation"]
    assert api(client, "GET", path + "/next")["action"] == "finish"
    return api(client, "POST", path + "/finish", "Finish")


@pytest.mark.parametrize("course", ["N01", "G01", "M01"])
def test_all_levels_bonuses_and_replay(client, course):
    api(client, "POST", "/learning/sessions", "Error", status=403, json={"course_id": course, "locale": "ar", "level": 2})
    api(client, "POST", f"/bonus/{course}/start", "Error", status=403, json={"locale": "ar"})
    first = None
    for level in (1, 2, 3):
        path = begin(client, course, level)
        private = [item["exercise"] for item in state(path)["queue"]]
        hashes = {item["content_hash"] for item in private}
        assert len(hashes) == 5
        assert all(item["source"] == "algorithmic" for item in private)
        result = solve(client, path)
        assert result["completed"] and result["xp_awarded"] == 20 * level
        assert api(client, "POST", path + "/finish") == result
        if level == 1:
            first = hashes
    replay = begin(client, course, locale="en")
    assert first.isdisjoint(item["exercise"]["content_hash"] for item in state(replay)["queue"])
    assert solve(client, replay)["xp_awarded"] == 0
    result = solve(client, begin(client, course, bonus=True))
    assert {key: value for key, value in result.items() if key != "assessment"} == {
        "completed": True, "mastery": 1.0, "xp_awarded": 35, "new_reward_ids": ["reward_" + course.lower()],
    }
    assert result["assessment"]["mastered_level"] == 3
    assert solve(client, begin(client, course, bonus=True))["new_reward_ids"] == []
    progress = api(client, "GET", "/progress", "Progress")
    assert progress["xp"] == 155
    assert progress["reward_ids"] == result["new_reward_ids"]
    assert next(item for item in progress["courses"] if item["course_id"] == course)["status"] == "completed"


@pytest.mark.parametrize("course", ["N01", "G01", "M01"])
def test_diagnostic_remediation_and_attempt_idempotence(client, course):
    path = begin(client, course)
    first = api(client, "GET", path + "/next")["exercise"]
    private = state(path)["queue"][0]["exercise"]
    if first["choices"]:
        wrong = next(choice["id"] for choice in first["choices"] if choice["id"] != private["answer"])
    else:
        wrong = str(int(private["answer"]) + 1)
    feedback = submit(client, path, first, wrong, "a")
    assert feedback["next_action"] == "retry" and feedback["hint"]
    assert submit(client, path, first, wrong, "a") == feedback
    submit(client, path, first, private["answer"], "a", status=409)
    diagnosis = submit(client, path, first, wrong, "b")["diagnosis"]
    assert "correct_choice_id" not in diagnosis and "remediation" not in diagnosis
    assert api(client, "GET", path + "/next")["diagnosis"] == diagnosis
    body = {"diagnosis_id": diagnosis["diagnosis_id"], "choice_id": "unknown"}
    result = api(client, "POST", path + "/diagnosis", "DiagnosisResult", json=body)
    assert not result["correct"] and result["remediation"]["ar"]
    assert api(client, "POST", path + "/diagnosis", json=body) == result
    assert state(path)["queue"][1]["exercise"]["skill_id"] == first["skill_id"]
    assert api(client, "GET", path + "/next")["exercise"]["exercise_id"] != first["exercise_id"]
    api(client, "POST", path + "/finish", "Error", status=409)


def test_auth_origin_ownership_and_catalog(client):
    health = api(client, "GET", "/health", "Health")
    assert health["mode"] == "local_demo"
    catalog = api(client, "GET", "/catalog", "Catalog")
    assert Counter(course["world_id"] for course in catalog["courses"]) == {"numeria": 5, "geometria": 5, "matheoria": 5}
    api(client, "GET", "/courses/N02", "Error", status=404)
    assert set(app.openapi()["paths"]) >= {PREFIX + route for route in CONTRACT["paths"]}

    original = api(client, "GET", "/me", "User")
    path = begin(client, "N01")
    credentials = {"pseudonym": "Voyage42", "password": "fiction-42-demo"}
    registered = api(client, "POST", "/auth/register", "User", status=201, json=credentials)
    assert not registered["guest"] and registered["user_id"] == original["user_id"]
    with transaction() as db:
        assert db.execute("PRAGMA foreign_keys").fetchone()[0]
        assert db.execute("SELECT password FROM users WHERE id=?", (registered["user_id"],)).fetchone()[0].startswith("$argon2id$")
    api(client, "POST", "/auth/logout", "Error", status=403, headers={"Origin": "http://elsewhere.invalid"})
    api(client, "POST", "/auth/logout", "Ack")
    api(client, "GET", path + "/next", "Error", status=401)
    api(client, "POST", "/auth/guest", "User", status=201)
    api(client, "GET", path + "/next", "Error", status=404)
    api(client, "POST", "/auth/login", "User", json=credentials)
    assert api(client, "GET", path + "/next")["action"] == "exercise"
    avatar = {"shape": "triangle", "color": "lilac", "eyes": "happy", "expression": "curious", "companion": "petal", "accessory_ids": []}
    assert api(client, "PUT", "/avatar", "Avatar", json=avatar) == avatar
    assert api(client, "GET", "/avatar", "Avatar") == avatar
    api(client, "PUT", "/avatar", "Error", status=403, json=avatar | {"accessory_ids": ["reward_n01"]})


def test_assisted_and_missing_essential_skill_prevent_mastery(client):
    path = begin(client, "N01")
    api(client, "POST", path + "/hint")
    outcome = solve(client, path)
    assert outcome["mastery"] == .8 and not outcome["completed"]
    assert outcome["assessment"]["solved"] == 5 and outcome["assessment"]["autonomous"] == 4
    assert outcome["assessment"]["missing_skills"] and outcome["assessment"]["mastered_level"] == 0
    api(client, "POST", "/learning/sessions", "Error", status=403, json={"course_id": "N01", "level": 2, "locale": "fr"})


@pytest.mark.parametrize("course", ["N01", "G01", "M01"])
def test_mock_groq_validated_pool_and_renewal(client, course, monkeypatch):
    observed = []
    monkeypatch.setattr(settings, "MODE", "adult_demo")
    monkeypatch.setattr(settings, "GROQ_ALLOWED", True)
    monkeypatch.setattr(settings, "GROQ_MODEL", "openai/gpt-oss-20b")

    class FakeClient:
        def __init__(self, **kwargs):
            from types import SimpleNamespace
            self.chat = SimpleNamespace(completions=SimpleNamespace(create=self.create))

        def __enter__(self):
            return self

        def __exit__(self, *_):
            pass

        def create(self, **kwargs):
            from types import SimpleNamespace
            observed.append(kwargs)
            request = json.loads(kwargs["messages"][1]["content"])
            items = {}
            for index, (key, operation) in enumerate(request["slots"].items()):
                skill = next(skill for skill, kinds in SKILLS.items() if operation in kinds)
                if operation == "convert":
                    items[key] = [index % len(PAIRS[0]), 1 + index // len(PAIRS[0])]
                else:
                    if skill == "g01_properties":
                        values = [index % 6]
                    elif operation == "perimeter":
                        values = [2 + index % 11]
                    else:
                        values = local_candidate(skill, 1, operation).values
                    fields = groq_pool.named_parameters(operation, 1)
                    items[key] = dict(zip(fields, values)) if fields else [index % 6, *values]
            return SimpleNamespace(choices=[SimpleNamespace(message=SimpleNamespace(content=json.dumps(items)))])

    monkeypatch.setattr(groq_pool, "Groq", FakeClient)
    first, second = begin(client, course), begin(client, course, locale="fr")
    one, two = ([item["exercise"] for item in state(session)["queue"]] for session in (first, second))
    assert {item["content_hash"] for item in one}.isdisjoint(item["content_hash"] for item in two)
    assert all(item["source"] == "groq_validated" for item in [*one, *two])
    assert len(observed) == 1
    expected_fields = {"course", "kind", "level", "locale", "formats", "slots",
                       {"N01": "integer_limits", "M01": "unit_pairs", "G01": "side_limits"}[course]}
    if course == "N01":
        expected_fields.add("number_rules")
    if course == "G01":
        expected_fields.add("scene_indices")
    assert set(json.loads(observed[0]["messages"][1]["content"])) == expected_fields
    with transaction() as db:
        assert all(row[0] == "groq_validated" and row[1] and row[2] for row in db.execute("SELECT provenance,generator,validated_at FROM pool"))


@pytest.mark.parametrize("failure", ["quota", "timeout", "invalid_json"])
def test_remote_failures_are_local_fallback(client, monkeypatch, failure):
    from types import SimpleNamespace

    monkeypatch.setattr(settings, "MODE", "adult_demo")
    monkeypatch.setattr(settings, "GROQ_ALLOWED", True)

    class FakeClient:
        def __init__(self, **kwargs):
            self.chat = SimpleNamespace(completions=SimpleNamespace(create=self.create))

        def __enter__(self):
            return self

        def __exit__(self, *_):
            pass

        def create(self, **_):
            request = httpx.Request("POST", "https://api.groq.com/")
            if failure == "quota":
                raise RateLimitError("test secret should never appear", response=httpx.Response(429, request=request), body=None)
            if failure == "timeout":
                raise APITimeoutError(request=request)
            return SimpleNamespace(choices=[SimpleNamespace(message=SimpleNamespace(content="non-json"))])

    monkeypatch.setattr(groq_pool, "Groq", FakeClient)
    assert api(client, "GET", begin(client, "M01") + "/next")["exercise"]["source"] == "algorithmic"
    assert api(client, "GET", "/health")["status"] == "degraded"


def test_no_remote_client_local_even_with_settings_present(client, monkeypatch):
    def unexpected(*_, **__):
        pytest.fail("local mode must not call Groq")
    monkeypatch.setattr(groq_pool, "Groq", unexpected)
    monkeypatch.setattr(settings, "GROQ_CONFIGURED", True)
    assert api(client, "GET", begin(client, "N01") + "/next")["exercise"]["source"] == "algorithmic"


def test_exact_boundaries_and_invalid_proposals():
    one = Candidate(skill="n01_compare", kind="middle", values=[20, 100, 99], context=0)
    assert hash_candidate(one) == hash_candidate(Candidate(skill=one.skill, kind=one.kind, values=[99, 100, 20], context=2))
    assert render(one, 1, "algorithmic")["answer"] == "99"
    for number, level in [(0, 1), (999, 1), (1000, 2), (999999, 3)]:
        exercise = render(Candidate(skill="n01_read", kind="read", values=[number], context=0), level, "algorithmic")
        assert exercise["answer"] == str(number)
        assert all(no_digits(text) for text in exercise["question"].values())
    assert normalize_response(" ١٢３۴ ") == "1234"
    for proposal, level in [
        (dict(skill="m01_convert", kind="convert", values=[1, 1, 3]), 3),
        (dict(skill="m01_convert", kind="convert", values=[100, -1, 1]), 1),
        (dict(skill="n01_compare", kind="max", values=[1, 1]), 1),
        (dict(skill="n01_place", kind="place", values=[2, 5]), 1),
        (dict(skill="g01_properties", kind="perimeter", values=[3]), 1),
    ]:
        with pytest.raises(ValueError):
            render(Candidate(**proposal, context=0), level, "algorithmic")
    for skill, kinds in SKILLS.items():
        for kind in kinds:
            for level in (1, 2, 3):
                for _ in range(12):
                    result = render(local_candidate(skill, level, kind), level, "algorithmic")
                    assert not MATH_DIGITS.search(json.dumps(result, ensure_ascii=False))


def no_digits(text):
    return not any(ch.isdecimal() for ch in text)


@pytest.mark.parametrize("value, locale, text", [
    (80, "fr", "quatre-vingts"), (80000, "fr", "quatre-vingt mille"),
    (100001, "en", "one hundred thousand and one"), (0, "ar", "صفر"),
    (200, "ar", "مئتان"), (2000, "ar", "ألفان"), (2030, "ar", "ألفان وثلاثون"),
    (203040, "ar", "مئتان وثلاثة آلاف وأربعون"), (200000, "ar", "مئتا ألف"),
])
def test_integer_words(value, locale, text):
    assert spell_integer(value, locale) == text


def test_journey_persists_in_order_and_follows_account(client):
    assert api(client, "GET", "/journey") == {"step": 0, "locale": None}
    api(client, "POST", "/journey", "Error", status=409, json={"step": 2})
    first = api(client, "POST", "/journey", json={"step": 0, "locale": "ar"})
    assert first == {"step": 1, "locale": "ar"}
    assert api(client, "POST", "/journey", json={"step": 0, "locale": "ar"}) == first
    look = {"shape": "hexagon", "color": "teal", "eyes": "oval", "expression": "encouraging", "companion": "orbit", "accessory_ids": ["scarf"]}
    assert api(client, "PUT", "/avatar", "Avatar", json=look) == look
    for step in range(1, 4):
        assert api(client, "POST", "/journey", json={"step": step}) == {"step": step + 1, "locale": "ar"}
    assert api(client, "POST", "/courses/G01/guide", "Ack") == {"ok": True}
    assert api(client, "POST", "/courses/G01/guide", "Ack") == {"ok": True}
    api(client, "POST", "/courses/G02/guide", "Error", status=404)
    credentials = {"pseudonym": "Cartographe42", "password": "fiction32-a"}
    api(client, "POST", "/auth/register", "User", status=201, json=credentials)
    api(client, "POST", "/auth/logout", "Ack")
    api(client, "POST", "/auth/login", "User", json=credentials)
    assert api(client, "GET", "/journey") == {"step": 4, "locale": "ar"}
    assert api(client, "GET", "/avatar", "Avatar") == look
    assert api(client, "GET", "/profile/details")["completed_guides"] == ["G01"]


def test_existing_v01_database_resumes_without_repeating_onboarding(tmp_path, monkeypatch):
    legacy = tmp_path / "before.sqlite3"
    monkeypatch.setattr(settings, "DB_PATH", legacy)
    with sqlite3.connect(legacy) as db:
        db.executescript(SCHEMA)
        db.execute("INSERT INTO users(id,pseudonym) VALUES('legacy','Fictif')")
        db.execute("INSERT INTO progress(user_id,course,level) VALUES('legacy','G01',2)")
    initialize()
    initialize()
    with transaction() as db:
        assert db.execute("PRAGMA user_version").fetchone()[0] == 6
        assert db.execute("SELECT step FROM journeys WHERE user_id='legacy'").fetchone()[0] == 4
        assert db.execute("SELECT level FROM progress WHERE user_id='legacy'").fetchone()[0] == 2


def test_each_square_qcm_has_one_exact_winner_even_when_rotated():
    for context in range(6):
        item = render(Candidate(skill="g01_properties", kind="identify", values=[], context=context), 1, "algorithmic")
        winners = []
        for option, figure in item["visuals"].items():
            points = FIGURES[figure["shape"]]
            if figure["turn"] == 45:
                # Matrix for a 45-degree rotation with uniform scale sqrt(2).
                points = [(x-y, x+y) for x, y in points]
            if is_square(points):
                winners.append(option)
        assert winners == [item["answer"]]
        assert set(item["traps"]) == set(item["visuals"]) - set(winners)


def test_square_rhombus_hint_and_remediation_target_angles(client):
    path = begin(client, "G01")
    public = api(client, "GET", path + "/next")["exercise"]
    option = next(option for option, shape in public["visuals"].items() if shape["shape"] == "rhombus")
    first = submit(client, path, public, option, "one")
    assert "feuille" in first["hint"]["fr"]
    diagnosis = submit(client, path, public, option, "two")["diagnosis"]
    answer = api(client, "POST", path + "/diagnosis", "DiagnosisResult", json={"diagnosis_id": diagnosis["diagnosis_id"], "choice_id": "unknown"})
    assert "feuille" in answer["remediation"]["fr"]


def test_groq_adapter_real_sdk_serialization_with_simulated_http(client, monkeypatch):
    from groq import Groq
    monkeypatch.setattr(settings, "GROQ_ALLOWED", True)
    monkeypatch.setattr(settings, "GROQ_MODEL", "openai/gpt-oss-20b")
    monkeypatch.setattr(settings, "GROQ_KEY", "fake-key-for-mock-only")
    seen = []

    def respond(request):
        seen.append(request.url.path)
        if request.url.path.endswith("/models"):
            return httpx.Response(200, json={"object": "list", "data": [
                {"id": settings.GROQ_MODEL, "object": "model", "created": 0, "owned_by": "fixture"}
            ]})
        payload = json.loads(request.content)
        if "tools" in payload:
            function = payload["tools"][0]["function"]
            assert function["strict"] and payload["tool_choice"]["function"]["name"] == function["name"]
            assert payload["parallel_tool_calls"] is False and payload["reasoning_effort"] == "low"
            return httpx.Response(200, json={"id": "chat-tool-test", "object": "chat.completion", "created": 0,
                "model": settings.GROQ_MODEL, "choices": [{"index": 0, "finish_reason": "tool_calls", "message": {
                    "role": "assistant", "tool_calls": [{"type": "function", "id": "audit",
                        "function": {"name": function["name"], "arguments": '{"selection":"a"}'}}]
                }}], "usage": {"prompt_tokens": 12, "completion_tokens": 5, "total_tokens": 17}})
        assert payload["response_format"]["json_schema"]["strict"] is True
        assert set(json.loads(payload["messages"][1]["content"])) >= {"slots", "course", "locale", "level"}
        assert payload["include_reasoning"] is False
        proposal = {"a": [3, 4], "b": [3, 0]}
        return httpx.Response(200, json={"id": "chat-sim", "object": "chat.completion", "created": 0,
            "model": settings.GROQ_MODEL, "choices": [{"index": 0, "finish_reason": "stop",
            "message": {"role": "assistant", "content": json.dumps(proposal)}}]})

    def mock_transport(**args):
        return Groq(**args, http_client=httpx.Client(transport=httpx.MockTransport(respond)))

    monkeypatch.setattr(groq_pool, "Groq", mock_transport)
    assert groq_pool.check_model()
    assert groq_pool.refresh("M01", 1, "course", "ar", ["m01_convert"]) == 1
    assert groq_pool.structured_call("companion_dialogue", groq_pool.closed({"selection": groq_pool.enum(["a"])}),
                                     "Choose a.", {}, 128) == {"selection": "a"}
    assert seen == ["/openai/v1/models", "/openai/v1/chat/completions", "/openai/v1/chat/completions"]


@pytest.mark.parametrize("course", ["N01", "G01", "M01"])
def test_mock_tutor_adapts_one_plan_per_exercise(client, monkeypatch, course):
    path = begin(client, course)
    initial = api(client, "GET", path + "/next")["exercise"]
    private = state(path)["queue"][0]["exercise"]
    if private["choices"]:
        bad = next(choice["id"] for choice in private["choices"] if choice["id"] != private["answer"])
    else:
        bad = str(int(private["answer"]) + 1)
    observed = []

    def fake(name, schema, instructions, payload, tokens):
        assert name == "tutor_plan"
        observed.append(payload)
        plan = {key: rule["enum"][0] for key, rule in schema["properties"].items()}
        Draft202012Validator(schema).validate(plan)
        return plan

    monkeypatch.setattr(settings, "MODE", "adult_demo")
    monkeypatch.setattr(settings, "GROQ_ALLOWED", True)
    monkeypatch.setattr(groq_pool, "structured_call", fake)
    submit(client, path, initial, bad, "wrong1")
    body = {"exercise_id": initial["exercise_id"], "kind": "hint"}
    support = api(client, "POST", path + "/coach", json=body)
    assert support["source"] == "groq_validated"
    assert support["example"]["question"]["fr"] != initial["question"]["fr"]
    assert observed[0]["wrong_responses"] == [tutor.response_fact(private, bad)]
    assert "expected" not in observed[0]
    assert observed[0]["operation"] == private["candidate"]["kind"]
    assert observed[0]["parameters"] == private["candidate"]["values"]
    assert observed[0]["question"] in private["question"].values()
    api(client, "POST", path + "/coach", json=body | {"kind":"explain"})
    diagnostic = submit(client, path, initial, bad, "wrong2")["diagnosis"]
    assert diagnostic["source"] == "groq_validated"
    assert len({choice["label"]["fr"] for choice in diagnostic["choices"]}) == len(diagnostic["choices"])
    assert "correct_id" not in diagnostic
    answer_body = {"diagnosis_id":diagnostic["diagnosis_id"], "choice_id":"unknown"}
    result = api(client, "POST", path + "/diagnosis", "DiagnosisResult", json=answer_body)
    assert result["source"] == "groq_validated" and "example" in result
    assert len(observed) == 1
    assert api(client, "POST", path + "/diagnosis", json=answer_body) == result
    follow_up = api(client, "GET", path + "/next")["exercise"]
    assert follow_up["source"] in ("groq_validated", "algorithmic") and follow_up["skill_id"] == initial["skill_id"]
    assert follow_up["exercise_id"] != initial["exercise_id"]
    for index, slot in enumerate(state(path)["queue"][1:]):
        current = api(client, "GET", path + "/next")["exercise"]
        assert submit(client, path, current, slot["exercise"]["answer"], f"finish{index}")["correct"]
    summary = api(client, "POST", path + "/finish", "Finish")
    assert summary["coach_summary"]["source"] == "groq_validated"
    assert summary["mastery"] == .8


def test_coach_offline_budget_and_rejects_unsafe_payload(client, monkeypatch):
    path = begin(client,"N01")
    item = api(client,"GET",path+"/next")["exercise"]
    body = {"exercise_id":item["exercise_id"], "kind":"explain"}
    monkeypatch.setattr(groq_pool, "structured_call", lambda *_: pytest.fail("unexpected remote call"))
    reply = api(client,"POST",path+"/coach",json=body)
    assert reply["source"] == "local" and "example" in reply
    api(client,"POST",path+"/coach","Error",status=422,json=body | {"prompt":"private text"})
    api(client,"POST",path+"/coach","Error",status=409,json=body | {"exercise_id":"other"})
    assert tutor.response_fact({"answer_type":"integer"},"0612345678") == "out_of_range"
    monkeypatch.setattr(settings,"MODE","adult_demo")
    monkeypatch.setattr(settings,"GROQ_ALLOWED",True)
    monkeypatch.setattr(settings,"GROQ_DAILY_LIMIT",0)
    assert api(client,"POST",path+"/coach",json=body)["source"] == "local"


def test_invalid_coach_cannot_replace_rules_or_enter_cache(client, monkeypatch):
    path = begin(client,"M01")
    item = api(client,"GET",path+"/next")["exercise"]
    monkeypatch.setattr(settings,"MODE","adult_demo")
    monkeypatch.setattr(settings,"GROQ_ALLOWED",True)

    def impossible(name, schema, instructions, context, tokens):
        return {key: rule["enum"][0] for key, rule in schema["properties"].items()} | {"practice": 999}

    monkeypatch.setattr(groq_pool,"structured_call",impossible)
    reply = api(client,"POST",path+"/coach",json={"exercise_id":item["exercise_id"],"kind":"explain"})
    assert reply["source"] == "local"
    with transaction() as db:
        assert db.execute("SELECT count(*) FROM tutor_plans").fetchone()[0] == 0


def test_authoring_reuses_only_a_generic_cached_plan(client, monkeypatch):
    monkeypatch.setattr(settings,"MODE","authoring")
    monkeypatch.setattr(settings,"GROQ_ALLOWED",True)
    seen = []

    def fake(name, schema, instructions, payload, tokens):
        seen.append(payload)
        return {key: rule["enum"][0] for key, rule in schema["properties"].items()}

    monkeypatch.setattr(groq_pool,"structured_call",fake)
    context = tutor.generic_context("G01","g01_properties",1)
    assert tutor.get_plan(context,generate=True)
    assert tutor.get_plan(context,generate=True)
    path = begin(client,"G01")
    item = api(client,"GET",path+"/next")["exercise"]
    response = api(client,"POST",path+"/coach",json={"exercise_id":item["exercise_id"],"kind":"explain"})
    assert len(seen) == 1 and "wrong_responses" not in seen[0] and "expected" not in seen[0]
    assert response["source"] in ("groq_validated","local")


def test_square_wire_schema_rejects_numeric_fields_on_properties():
    props = {"skill":"g01_properties","kind":"identify","context":1}
    perimeter = {"skill":"g01_perimeter","kind":"perimeter","context":1}
    properties = Draft202012Validator(groq_pool.candidate_schema("g01_properties", 1))
    sides = Draft202012Validator(groq_pool.candidate_schema("g01_perimeter", 1))
    assert properties.is_valid(props)
    assert not properties.is_valid(props | {"values":[4]})
    with pytest.raises(ValueError):
        groq_pool.parse_candidate(props | {"values":[4]})
    assert sides.is_valid(perimeter | {"side_cm":5})
    assert not sides.is_valid(perimeter | {"side_cm":25})
    assert groq_pool.parse_candidate(props).values == []
    assert groq_pool.parse_candidate(perimeter | {"side_cm":5}).values == [5]


@pytest.mark.parametrize("level", [1, 2, 3])
def test_conversion_tutor_choices_are_exact_and_distinct(level):
    candidate = local_candidate("m01_convert", level, "convert")
    exercise = render(candidate, level, "algorithmic")
    context = tutor.generic_context("M01", "m01_convert", level) | {
        "exercise": candidate.model_dump(), "expected": int(exercise["answer"]),
    }
    activities = {}
    seen = {tuple(candidate.values)}
    for step in tutor.STEPS:
        choices = tutor.conversion_options(context, step)
        assert choices
        for values in choices.values():
            assert tuple(values) not in seen
            seen.add(tuple(values))
            exercise = render(candidate.model_copy(update={"values": values}), level, "algorithmic")
            if step == "example":
                assert exercise["answer"] != str(context["expected"])
        activities[step] = {"conversion": next(iter(choices)), "context": 0}
    raw = {"method": tutor.methods_for(context)[0], "encouragement": "one_step", **activities}
    Draft202012Validator(tutor.plan_schema(context)).validate(raw)
    assert tutor.valid_plan(raw, context)["practice"]["kind"] == "convert"


@pytest.fixture
def numeria_client(client, monkeypatch):
    for cid in content.NUMERIA:
        path = "courses/" + cid + ".json"
        course = json.loads((content.SOURCE / path).read_text(encoding="utf-8"))
        monkeypatch.setitem(content.COURSES, cid, course)
        monkeypatch.setitem(content.ENTRIES, cid, dict(content.ENTRIES[cid], status="reference", file=path))
    return client


@pytest.fixture
def premium_client(numeria_client, monkeypatch):
    for cid in content.EXTENDED_COURSES:
        path = f'courses/{cid}.json'
        course = json.loads((content.SOURCE / path).read_text(encoding='utf-8'))
        monkeypatch.setitem(content.COURSES, cid, course)
        monkeypatch.setitem(content.ENTRIES, cid, dict(content.ENTRIES[cid], status='reference', file=path))
        monkeypatch.setitem(content.REWARDS, course['bonus']['reward_id'], course['bonus']['reward_name'])
    return numeria_client


def test_numeria_demo_guide_levels_rewards_and_deduplication(numeria_client):
    client = numeria_client
    for cid in ["N05", "N04", "N03", "N02", "N01", "G01", "M01"]:
        assert state(begin(client, cid))["info"]["level"] == 1
        api(client, "POST", "/learning/sessions", status=403, json={"course_id": cid, "level": 2, "locale": "fr"})
    assert all(not course["prerequisites"] for course in api(client, "GET", "/catalog")["courses"])
    for cid in content.NUMERIA:
        private_guide = content.NUMERIA[cid]
        course = api(client, "GET", "/courses/" + cid)
        assert "correct" not in course["guide"] and "explain" not in course["guide"]
        assert "success" not in course["manipulation"]
        guide = "/courses/" + cid + "/guide"
        choice = private_guide["guide"]["correct"]
        success_state = private_guide["manipulation"]["success"]
        assert not api(client, "POST", guide + "/activity", json={"state": {}})["correct"]
        assert api(client, "POST", guide + "/activity", json={"state": success_state})["correct"]
        api(client, "POST", guide, status=422)
        api(client, "POST", guide + "/check", status=422, json={"choice": choice, "state": {}})
        wrong_choice = next(option for option in course["guide"]["options"] if option != choice)
        assert not api(client, "POST", guide + "/check", json={"choice": wrong_choice, "state": success_state})["correct"]
        payload = {"choice": choice, "state": success_state}
        assert api(client, "POST", guide + "/check", json=payload)["correct"]
        api(client, "POST", guide, json=payload)
        first = set()
        for level in (1, 2, 3):
            path = begin(client, cid, level)
            queue = [item["exercise"] for item in state(path)["queue"]]
            hashes = {item["content_hash"] for item in queue}
            assert len(queue) == len(hashes) == 5
            assert set(content.essential(content.COURSES[cid])) <= {item["skill_id"] for item in queue}
            assert solve(client, path)["completed"]
            if level == 1:
                first = hashes
        replay = begin(client, cid, locale="en")
        assert first.isdisjoint(item["exercise"]["content_hash"] for item in state(replay)["queue"])
        assert solve(client, begin(client, cid, bonus=True))["new_reward_ids"] == ["reward_" + cid.lower()]
        assert solve(client, begin(client, cid, bonus=True))["new_reward_ids"] == []


@pytest.mark.parametrize(("kind", "values", "level", "skill", "expected", "accepted", "rejected"), [
    ("fraction_add", [1, 3, 1, 6], 2, "n04_calculate", "1/2", "۲/۴", "1/0"),
    ("decimal_add", [10, 20], 1, "n05_calculate", "0.3", "٠,٣٠", "3e-1"),
    ("decimal_add", [125, 25], 2, "n05_calculate", "1.5", "1,50", "NaN"),
    ("division_remainder", [27, 9, 1], 1, "n03_divide", "0", "۰", "0.0"),
    ("subtract", [42, 42], 1, "n02_sub", "0", "0", "--1"),
])
def test_numeria_exact_inputs(kind, values, level, skill, expected, accepted, rejected):
    from backend.app.math_engine import correct
    exercise = render(Candidate(skill=skill, kind=kind, values=values, context=1), level, "algorithmic")
    assert exercise["answer"] == expected
    assert correct(exercise, normalize_response(accepted))
    with pytest.raises(ValueError):
        correct(exercise, normalize_response(rejected))


@pytest.mark.parametrize(("answer_type", "expected", "response"), [
    ("integer", "5", "-5"),
    ("integer", "5", "−٥"),
    ("decimal", "3.5", "-3,5"),
    ("fraction", "3/4", "-3/4"),
    ("integer", "10", "11"),
])
def test_wrong_signed_and_normalized_answers_stay_wrong(answer_type, expected, response):
    from backend.app.math_engine import correct
    assert not correct({"answer_type": answer_type, "answer": expected}, normalize_response(response))


@pytest.mark.parametrize(("skill", "kind", "values", "level"), [
    ("n02_sub", "subtract", [18, 42], 1),
    ("n03_divide", "divide_exact", [29, 5], 1),
    ("n03_divide", "division_remainder", [20, 0, 1], 1),
    ("n04_calculate", "fraction_add", [1, 0, 1, 6], 2),
    ("n04_compare", "compare_fraction", [1, 7, 1, 9], 3),
    ("n05_calculate", "decimal_add", [101, 200], 1),
])
def test_numeria_rejects_incompatible_generation(skill, kind, values, level):
    with pytest.raises(ValueError):
        render(Candidate(skill=skill, kind=kind, values=values, context=0), level, "groq_validated")


@pytest.mark.parametrize(("course", "skill"), [
    ("N02", "n02_add"), ("N03", "n03_divide"), ("N04", "n04_calculate"), ("N05", "n05_calculate"),
])
def test_numeria_tutoring_uses_distinct_validated_activities(course, skill):
    context = tutor.generic_context(course, skill, 1)
    options = tutor.numeria_activities(context)
    raw = {"method": "use_model", "encouragement": "one_step",
           **{step: {"activity": next(iter(options[step])), "context": 0} for step in tutor.STEPS}}
    Draft202012Validator(tutor.plan_schema(context)).validate(raw)
    plan = tutor.valid_plan(raw, context)
    assert len({hash_candidate(Candidate.model_validate(plan[step])) for step in tutor.STEPS}) == 3
    exercise = render(Candidate.model_validate(plan["diagnostic"]), 1, "groq_validated")
    diagnosis = tutor.adapt_diagnosis({"public": {"diagnosis_id": "test"}}, plan, 1)
    assert next(c["label"]["fr"] for c in diagnosis["public"]["choices"] if c["id"] == diagnosis["correct_id"]) == exercise["answer"]


@pytest.mark.parametrize("registered", [False, True])
def test_independent_mastery_persists(numeria_client, registered):
    client = numeria_client
    credentials = {"pseudonym": "Fictif151", "password": "scenario-fictif-151"}
    if registered:
        api(client, "POST", "/auth/register", status=201, json=credentials)
    path = begin(client, "N04")
    for index, item in enumerate(state(path)["queue"]):
        private = item["exercise"]
        if index < 2:
            api(client, "POST", path + "/hint")
        submit(client, path, private, private["answer"], index)
    outcome = api(client, "POST", path + "/finish", "Finish")
    assert not outcome["completed"]
    assert outcome["assessment"] | {"missing_skills": []} == {
        "autonomous": 3, "solved": 5, "assisted": 2, "total": 5, "missing_skills": [], "mastered_level": 0,
    }
    assert solve(client, begin(client, "N04"))["assessment"]["mastered_level"] == 1
    assert solve(client, begin(client, "N04", 2))["assessment"]["mastered_level"] == 2
    assert begin(client, "N04", 3)
    assert begin(client, "N04", bonus=True)
    assert begin(client, "N04", 1)
    if registered:
        api(client, "POST", "/auth/logout")
        api(client, "POST", "/auth/login", json=credentials)
    details = api(client, "GET", "/profile/details")
    assert details["mastered_levels"] == {"N04": 2}
    api(client, "POST", "/learning/sessions", status=403, json={"course_id": "N05", "level": 2, "locale": "fr"})


@pytest.mark.parametrize("remote", [False, True])
def test_dialogue_novelty_private_practice_and_provenance(numeria_client, monkeypatch, remote):
    client = numeria_client
    url = "/courses/N04/companion"
    if remote:
        monkeypatch.setattr(settings, "MODE", "adult_demo")
        monkeypatch.setattr(settings, "GROQ_ALLOWED", True)
    calls = []

    def fake(name, schema, instructions, payload, tokens):
        assert remote and name == "companion_dialogue"
        assert set(payload) == {'topic', 'operation', 'activities', 'methods'}
        assert all(isinstance(number, int) for operands in payload['activities'] for number in operands)
        fields = schema["properties"]
        calls.append(payload)
        return {key: value["enum"][0] for key, value in fields.items()}

    monkeypatch.setattr(groq_pool, "structured_call", fake)
    turns = [api(client, "POST", url, json={"phase": "guide", "intent": intent})
             for intent in ["another"] * 3 + ["example"] * 3]
    assert len({turn["strategy"] for turn in turns[:3]}) == 3
    assert len({turn["example"]["question"]["fr"] for turn in turns}) == 6
    assert {turn["source"] for turn in turns} == {"groq_validated" if remote else "local"}
    assert len(calls) == (6 if remote else 0)
    with transaction() as db:
        row = db.execute("SELECT payload FROM tutor_dialogues WHERE scope='N04/guide'").fetchone()
        history = json.loads(row[0])["history"]
    assert len({entry["signature"] for entry in history}) == 6

    practice_url = "/courses/N02/companion"
    reply = api(client, "POST", practice_url, json={"phase": "intro", "intent": "question"})
    question = reply["question"]
    assert question["answer_type"] == "integer" and question["choices"] == []
    assert "answer" not in question and "explanation" not in question
    with transaction() as db:
        row = db.execute("SELECT payload FROM tutor_dialogues WHERE scope='N02/guide'").fetchone()
        active = json.loads(row[0])["question"]
    body = {"phase": "intro", "exercise_id": question["exercise_id"]}
    assert not api(client, "POST", practice_url + "/answer", json=body | {"response": str(int(active["answer"]) + 1)})["correct"]
    assert api(client, "POST", practice_url + "/answer", json=body | {"response": active["answer"]})["correct"]
    assert api(client, "GET", "/profile/details")["mastered_levels"] == {}
    api(client, "POST", url, status=422, json={"phase": "guide", "intent": "hint", "text": "free text"})


def test_provider_429_honors_retry_after(client, monkeypatch):
    class Limited:
        def __init__(self, **kwargs):
            from types import SimpleNamespace
            self.chat = SimpleNamespace(completions=SimpleNamespace(create=self.create))

        def __enter__(self):
            return self

        def __exit__(self, *args):
            pass

        def create(self, **kwargs):
            response = httpx.Response(429, request=httpx.Request("POST", "https://api.groq.com"),
                                      headers={"retry-after": "45"})
            raise RateLimitError("rate limit", response=response, body=None)

    monkeypatch.setattr(groq_pool, "Groq", Limited)
    monkeypatch.setattr(settings, "MODE", "adult_demo")
    monkeypatch.setattr(settings, "GROQ_ALLOWED", True)
    reply = api(client, "POST", "/courses/N01/companion", json={"phase": "intro", "intent": "explain"})
    assert reply["source"] == "local" and not groq_pool.reserve("different-scope", 0)
    with transaction() as db:
        assert db.execute("SELECT count FROM groq_budget").fetchone()[0] == 1


@pytest.mark.parametrize("skill,operation,fields,answer", [
    ("g01_properties", "angles", {"scene": 2}, "4"),
    ("g01_perimeter", "perimeter", {"side_cm": 6}, "24"),
    ("n01_compare", "middle", {"first": 200, "second": 145, "third": 380}, "200"),
    ("n02_add", "add", {"left": 52, "right": 19}, "71"),
    ("n03_divide", "division_remainder", {"divisor": 5, "quotient": 4, "remainder": 2, "asked": 1}, "2"),
    ("n04_calculate", "fraction_add", {"left_numerator": 1, "right_numerator": 3, "denominator": 5}, "4/5"),
    ("n05_calculate", "decimal_add", {"left_tenths": 12, "right_tenths": 24}, "3.6"),
])
def test_named_proposals_decode_and_recompute_exact_answers(skill, operation, fields, answer):
    schema = Draft202012Validator(groq_pool.batch_schema({"a": (skill, operation)}, 1))
    assert schema.is_valid({"a": fields})
    assert not schema.is_valid({"a": fields | {"answer": 10}})
    candidate = groq_pool.batch_candidate(skill, operation, fields, 1)
    assert render(candidate, 1, "groq_validated")["answer"] == answer


def test_middle_explanation_rejects_unrelated_strategy_and_keeps_scope(client, monkeypatch):
    path = begin(client, "N01")
    assessment = render(Candidate(skill="n01_compare", kind="middle", values=[145, 302, 478], context=0), 1, "algorithmic")
    with transaction(write=True) as db:
        sid = path.split("/")[-1]
        uid = db.execute("SELECT user_id FROM lessons WHERE id=?", (sid,)).fetchone()[0]
        active = learning.load(db, uid, sid)
        active["queue"][0]["exercise"] = assessment
        learning.save(db, active)
    submit(client, path, assessment, "145", 1)
    monkeypatch.setattr(settings, "MODE", "adult_demo")
    monkeypatch.setattr(settings, "GROQ_ALLOWED", True)

    def unrelated(name, schema, instructions, payload, tokens):
        assert payload["skill"] == "n01_compare"
        assert payload["current"] == {
            "operation": "middle", "parameters": [145, 302, 478], "question": assessment["question"]["fr"],
            "answer_type": "integer", "choices": ["145", "302", "478"], "response": 145,
        }
        assert all(c["kind"] == "middle" for c in payload["activities"].values())
        return {"selection": "groups_a"}

    monkeypatch.setattr(groq_pool, "structured_call", unrelated)
    results = [api(client, "POST", "/courses/N01/companion", json={
        "phase": "play", "session_id": path.split("/")[-1], "exercise_id": assessment["exercise_id"], "intent": "another",
    }) for _ in range(3)]
    assert len({result["hint"]["fr"] for result in results}) == 3
    assert len({result["example"]["question"]["fr"] for result in results}) == 3
    assert all(result["source"] == "local" and "sacs" not in result["hint"]["fr"] for result in results)
    assert all("302" not in result["example"]["explanation"]["fr"] or
               not result["example"]["explanation"]["fr"].endswith("302.") for result in results)


def test_middle_diagnosis_uses_only_its_operands():
    candidate = Candidate(skill="n01_compare", kind="middle", values=[100, 250, 400], context=0)
    positions = set()
    for seed in range(20):
        result = tutor.adapt_diagnosis({"public": {"diagnosis_id": str(seed)}},
                                      {"diagnostic": candidate.model_dump()}, 1)
        choices = result["public"]["choices"]
        assert {item["label"]["fr"] for item in choices} == {"100", "250", "400", "Je ne sais pas"}
        assert next(option["label"]["fr"] for option in choices if option["id"] == result["correct_id"]) == "250"
        positions.add(next(i for i, option in enumerate(choices) if option["id"] == result["correct_id"]))
    assert positions == {0, 1, 2}


def test_meter_observes_usage_and_concurrent_limits(client, monkeypatch):
    from concurrent.futures import ThreadPoolExecutor
    from types import SimpleNamespace
    from backend.app import groq_meter, groq_metrics
    monkeypatch.setattr(settings, "GROQ_DAILY_LIMIT", 200)
    monkeypatch.setattr(settings, "GROQ_DAILY_TOKEN_LIMIT", 180000)
    monkeypatch.setattr(settings, "GROQ_MINUTE_LIMIT", 30)
    monkeypatch.setattr(settings, "GROQ_MINUTE_TOKEN_LIMIT", 8000)

    def reserve():
        try:
            return groq_meter.admit("companion_dialogue", 3000)
        except groq_meter.BudgetExhausted:
            return None

    with ThreadPoolExecutor(max_workers=4) as workers:
        holds = [hold for hold in workers.map(lambda _: reserve(), range(4)) if hold]
    assert len(holds) == 2
    for ticket, path in holds:
        groq_meter.settle(ticket, path, "200", SimpleNamespace(prompt_tokens=500, completion_tokens=100, total_tokens=600))
        groq_meter.validated(groq_meter.Proposal({}, ticket, path), 1)
    with transaction() as db:
        report = groq_metrics.snapshot(db, groq_meter.utc_day(time.time()))
    assert report["internal_requests"] == 2
    assert report["features"][0]["tokens_measured"] == 1200 and report["features"][0]["accepted"] == 2

    monkeypatch.setattr(settings, "GROQ_MINUTE_LIMIT", 2)
    with pytest.raises(groq_meter.BudgetExhausted, match="minute_requests"):
        groq_meter.admit("tutor_plan", 100)
    monkeypatch.setattr(settings, "GROQ_MINUTE_LIMIT", 30)
    assert groq_meter.admit("tutor_plan", 100)
    with transaction(write=True) as db:
        db.execute("UPDATE groq_budget SET count=200")
    with pytest.raises(groq_meter.BudgetExhausted, match="daily_requests"):
        groq_meter.admit("tutor_plan", 100)


def test_meter_daily_tokens_and_provider_headers_block_without_sending(client, monkeypatch):
    from backend.app import groq_meter, tutor
    monkeypatch.setattr(settings, "GROQ_ALLOWED", True)
    monkeypatch.setattr(settings, "GROQ_DAILY_TOKEN_LIMIT", 180000)
    with transaction(write=True) as db:
        now = time.time()
        db.execute("INSERT INTO groq_usage(day,started,feature,estimate,total_tokens,status) VALUES(?,?,?,?,?,?)",
                   (groq_meter.utc_day(now), now - 100, "tutoring", 179900, 179900, "200"))
    with pytest.raises(groq_meter.BudgetExhausted, match="daily_tokens"):
        groq_meter.admit("tutor_plan", 101)
    assert tutor.get_plan(tutor.generic_context("N01", "n01_compare", 1), generate=True) is None
    with transaction() as db:
        assert db.execute("SELECT reason FROM groq_fallback").fetchone()[0] == "daily_tokens"
    ticket, path = groq_meter.admit("tutor_plan", 50)
    groq_meter.settle(ticket, path, "200", headers={"x-ratelimit-remaining-tokens": "0", "x-ratelimit-reset-tokens": "9s"})
    with pytest.raises(groq_meter.BudgetExhausted, match="provider_tokens"):
        groq_meter.admit("tutor_plan", 10)


@pytest.mark.parametrize("course,count", [("N02", 4), ("G01", 6), ("M01", 5)])
def test_premium_preparation_and_private_solutions(numeria_client, course, count):
    client = numeria_client
    endpoint = f"/courses/{course}/pedagogy"
    response = api(client, "GET", endpoint + "/1")
    assert response["format"] == "premium-1" and len(response["concepts"]) == count
    assert len(response["required"]) == count and response["checked"] == []
    session = {"course_id": course, "level": 1, "locale": "fr"}
    assert api(client, "POST", "/learning/sessions", status=403, json=session | {"level": 2})["code"] == "level_locked"
    started = api(client, "POST", "/learning/sessions", status=201, json=session)
    assert api(client, "GET", endpoint + "/1")["checked"] == []
    for concept in response["concepts"]:
        assert not {"answer", "expected", "practice_answer", "candidate"} & set(concept["practice"])
        assert all("spec" not in stage["visual"] for stage in concept["stages"])
    api(client, "POST", endpoint + "/1.42/check", status=404, json={"response": "1"})
    api(client, "POST", f"/courses/{course}/companion", status=404, json={
        "phase": "guide", "intent": "steps", "concept_id": "1.42",
    })
    path = "/learning/sessions/" + started["session_id"]
    assert all(premium.covered(Candidate.model_validate(slot["exercise"]["candidate"]), 1) for slot in state(path)["queue"])
    for concept in response["required"]:
        _, _, practice = premium.card(course, concept)
        assert api(client, "POST", endpoint + "/" + concept + "/check", json={"response": premium.stable_exercise(practice, 1)["answer"]})["correct"]
    assert api(client, "GET", endpoint + "/1")["checked"] == response["required"]
    assert api(client, "GET", "/progress")["xp"] == 0


def test_premium_guided_turn_waits_checks_advances_and_varies(numeria_client):
    client = numeria_client
    path = "/courses/N02/companion"
    body = {"phase": "guide", "concept_id": "1.1", "intent": "steps"}
    first = api(client, "POST", path, json=body)
    assert first["source"] == "local" and first["guided"]["step"] == 1
    assert "7 + 5" in first["question"]["question"]["fr"]
    assert all(state["digit"] is None for state in first["guided"]["stage"]["visual"]["states"])
    initial_question = first["question"]["exercise_id"]
    wrong = api(client, "POST", path + "/answer", json={"phase": "guide", "exercise_id": initial_question, "response": "1"})
    assert not wrong["correct"] and wrong["turn"]["question"]["exercise_id"] == initial_question
    right = api(client, "POST", path + "/answer", json={"phase": "guide", "exercise_id": initial_question, "response": "12"})
    assert right["correct"] and right["turn"]["guided"]["step"] == 2
    assert right["turn"]["guided"]["stage"]["visual"]["states"][0]["carry_out"] == 1
    assert right["turn"]["guided"]["stage"]["visual"]["states"][1]["digit"] is None
    api(client, "POST", path + "/answer", status=409, json={"phase": "guide", "exercise_id": initial_question, "response": "12"})
    after = right["turn"]["question"]["exercise_id"]
    assert api(client, "POST", path + "/answer", json={"phase": "guide", "exercise_id": after, "response": "4"})["correct"]
    turns = [api(client, "POST", path, json=body | {"intent": "another"}) for _ in range(3)]
    assert len({turn["strategy"] for turn in turns}) == 3
    assert len({turn["example"]["question"]["fr"] for turn in turns}) == 3
    assert api(client, "GET", "/progress")["xp"] == 0


@pytest.mark.parametrize("course", sorted(premium.COURSE_IDS))
def test_all_premium_levels_and_guided_resolution(premium_client, course):
    client = premium_client
    for level in (1, 2, 3):
        data = api(client, "GET", f"/courses/{course}/pedagogy/{level}")
        assert data["format"] == premium.VERSION
        variants = {(skill, kind) for skill, kinds in learning.lesson_slots(learning.plan_for(course, level, "course"), level)
                    for kind in kinds}
        examples = [premium.card(course, concept)[1] for concept in data["required"]]
        covered = {(example.skill, example.kind) for example in examples}
        assert covered == variants
        for concept in data["concepts"]:
            check = premium.card(course, concept["id"])[2]
            assert api(client, "POST", f"/courses/{course}/pedagogy/{concept['id']}/check",
                       json={"response": premium.stable_exercise(check, level)["answer"]})["correct"]
    path = f"/courses/{course}/companion"
    selected = "1.0"
    turn = api(client, "POST", path, json={"phase": "guide", "concept_id": selected, "intent": "steps"})
    assert turn["guided"]["step"] == 1 and turn["source"] == "local"
    while not turn["guided"]["done"]:
        assert "answer" not in turn["question"]
        with transaction() as db:
            row = db.execute("SELECT payload FROM tutor_dialogues WHERE scope=?", (course + "/guide",)).fetchone()
            model = json.loads(row[0])["question"]
        correct_value = model["points"][model["index"]]["question"]["answer"]
        reply = api(client, "POST", path + "/answer", json={"phase": "guide", "exercise_id": turn["question"]["exercise_id"],
                                                            "response": correct_value})
        assert reply["correct"] and reply["turn"]["guided"]["step"] == turn["guided"]["step"] + 1
        turn = reply["turn"]
    assert api(client, "GET", "/progress")["xp"] == 0


@pytest.mark.parametrize('course', sorted(content.EXTENDED_COURSES))
def test_extension_progression_and_bonus(premium_client, course):
    client = premium_client
    api(client, 'POST', '/learning/sessions', status=403, json={'course_id': course, 'locale': 'ar', 'level': 2})
    for level, locale in enumerate(('fr', 'en', 'ar'), start=1):
        path = begin(client, course, level, locale=locale)
        items = [row['exercise'] for row in state(path)['queue']]
        assert len({item['content_hash'] for item in items}) == 5
        assert all(item['source'] == 'algorithmic' and premium.covered(Candidate.model_validate(item['candidate']), level)
                   for item in items)
        assert solve(client, path)['xp_awarded'] == 20 * level
    reward_id = content.COURSES[course]['bonus']['reward_id']
    assert solve(client, begin(client, course, bonus=True))['new_reward_ids'] == [reward_id]
    assert solve(client, begin(client, course, bonus=True))['new_reward_ids'] == []


@pytest.mark.parametrize('course', sorted(content.EXTENDED_COURSES))
def test_extension_diagnosis_finds_a_distinct_remediation(premium_client, course):
    test_diagnostic_remediation_and_attempt_idempotence(premium_client, course)


@pytest.mark.parametrize('course', sorted(content.EXTENDED_COURSES))
def test_extension_pool_accepts_new_candidates_and_rejects_invalid_ones(premium_client, course, monkeypatch):
    monkeypatch.setattr(settings, 'GROQ_ALLOWED', True)
    level = 3
    plan = learning.plan_for(course, level, 'course')
    slots = groq_pool.batch_slots(plan, level)

    def mock(name, schema, instructions, payload, tokens):
        assert name == 'exercise_proposals' and set(slots) == set(payload['slots'])
        result = {}
        seen = set()
        for key, (skill, kind) in slots.items():
            options = (local_candidate(skill, level, kind) for _ in range(150))
            item = next(option for option in options if hash_candidate(option) not in seen)
            seen.add(hash_candidate(item))
            result[key] = ({'parameters': item.values} if kind == 'shape_property' else
                           dict(zip(premium.extended_math.fields(kind), item.values)))
        first = next(iter(result.values()))
        field = next(iter(first))
        first[field] = [-1] if field == 'parameters' else -1
        Draft202012Validator(schema).validate(result)
        return result

    monkeypatch.setattr(groq_pool, 'structured_call', mock)
    assert groq_pool.refresh_pool(course, level, 'course', 'ar', plan, 0) == len(slots) - 1


def test_compact_planner_reuses_only_the_same_validated_selection(premium_client, monkeypatch):
    monkeypatch.setattr(settings, 'MODE', 'adult_demo')
    monkeypatch.setattr(settings, 'GROQ_ALLOWED', True)
    monkeypatch.setattr(dialogue, 'STRATEGY_CACHE', type(dialogue.STRATEGY_CACHE)())
    seed = premium.card('M05', '1.0')[1]
    methods = {method['id']: method for method in premium.sheet_for(seed, 1)['methods']}
    context = {'course': 'M05', 'skill': seed.skill, 'level': 1, 'intent': 'explain', 'phase': 'guide', 'locale': 'fr'}
    calls = []

    def mock(name, schema, instructions, payload, tokens):
        calls.append(payload)
        return {'selection': 'a', 'support': 'model'}

    monkeypatch.setattr(groq_pool, 'structured_call', mock)
    first = dialogue.select_strategy(context, list(methods), [seed], methods)
    assert first[2] == 'groq_validated'
    assert dialogue.select_strategy(context, list(methods), [seed], methods) == first
    assert len(calls) == 1
    assert dialogue.select_strategy(context | {'errors': [2]}, list(methods), [seed], methods)[2] == 'groq_validated'
    assert len(calls) == 2
    assert dialogue.select_strategy(context | {'intent': 'hint'}, list(methods), [], methods)[2] == 'local'
    assert len(calls) == 2


def test_companion_uses_exact_scene_and_keeps_private_checks(numeria_client, monkeypatch):
    def unexpected(*_args):
        pytest.fail("A visible teaching step uses no remote call")

    monkeypatch.setattr(settings, "MODE", "adult_demo")
    monkeypatch.setattr(settings, "GROQ_ALLOWED", True)
    monkeypatch.setattr(groq_pool, "structured_call", unexpected)
    url = "/courses/N02/companion"
    body = {"phase": "guide", "concept_id": "1.1", "intent": "step", "locale": "ar"}
    first = api(numeria_client, "POST", url, json=body | {"frame": {"step": 0}})
    assert first["action"] == {"kind": "highlight", "course": "N02", "card": "1.1", "step": 0}
    waiting = api(numeria_client, "POST", url, json=body | {"frame": {"step": 1}})
    assert waiting["action"]["kind"] == "recommend_manipulation"
    assert "42" not in waiting["hint"]["fr"]
    done = api(numeria_client, "POST", url, json=body | {"frame": {"step": 1, "completed": True}})
    assert done["action"]["kind"] == "show_animation" and done["hint"] != waiting["hint"]
    basics = api(numeria_client, "POST", url, json=body | {"intent": "prerequisite", "frame": {"step": 1}})
    assert basics["action"]["kind"] == "review_prerequisite"
    assert basics["action"]["course"] == "N01"
    for invalid in ({"step": 32}, {"step": "1"}, {"step": 0, "completed": True}, {"step": 1, "code": "alert()"}):
        api(numeria_client, "POST", url, status=422, json=body | {"frame": invalid})
    assert api(numeria_client, "GET", "/progress")["xp"] == 0


def test_premium_context_coverage_all_cards():
    for (course, card_id), card in premium.load()[1].items():
        concept, example, _ = card
        level = int(card_id.split(".")[0])
        scene = coach_context.scene(course, card_id, card, 0, False)
        notes = coach_context.knowledge(course, card_id, example, level, "en")
        assert notes["objective"] == concept["learning_outcome"]["en"]
        assert all(notes["review"].values()) and len(notes["methods"]) >= 2
        selected, _, methods, eligible, _, _ = premium_tutor.choices({"level": level, "skill": example.skill,
            "course": course, "concept_id": card_id, "intent": "step"}, [], premium.stable_exercise(example, level))
        assert selected == (course, card_id) and methods and eligible
        assert scene["stage"]["visual"]["kind"] in premium.VISUALS


@pytest.mark.parametrize("provider", ["valid", "unknown", "abstain"])
def test_contextual_planner_sends_only_authorized_scene_knowledge(numeria_client, monkeypatch, provider):
    monkeypatch.setattr(settings, "MODE", "adult_demo")
    monkeypatch.setattr(settings, "GROQ_ALLOWED", True)
    calls = []

    def simulated(name, schema, instructions, payload, tokens):
        calls.append(name)
        assert payload["knowledge"]["visual"] == "integer_columns"
        assert payload["knowledge"]["objective"]
        assert not {"current", "errors", "practice", "previous", "visited", "skills", "scene", "session_id"} & payload.keys()
        assert "Never provide text" in instructions
        selection = schema["properties"]["selection"]["enum"][0]
        return {"selection": selection if provider == "valid" else "z" if provider == "abstain" else "execute_code",
                "support": "model"}

    monkeypatch.setattr(groq_pool, "structured_call", simulated)
    url = "/courses/N02/companion"
    result = api(numeria_client, "POST", url, json={"phase": "guide", "concept_id": "1.1", "intent": "example",
        "frame": {"step": 1}, "locale": "en"})
    assert calls == ["companion_dialogue"]
    assert result["source"] == ("groq_validated" if provider == "valid" else "local")
    assert result["action"] == {"kind": "show_example", "course": "N02", "card": "1.1", "method": result["strategy"]}


def test_recent_companion_cards_are_private_and_reused(numeria_client):
    url = "/courses/N02/companion"
    first = api(numeria_client, "POST", url, json={"phase": "guide", "concept_id": "1.3", "intent": "step", "frame": {"step": 0}})
    assert first["action"]["card"] == "1.3"
    previous = api(numeria_client, "POST", url, json={"phase": "guide", "intent": "example"})
    assert previous["strategy"].startswith("n02_sub.")
    with TestClient(app, headers={"Origin": ORIGIN}) as another:
        assert another.post(PREFIX + "/auth/guest").status_code == 201
        new = api(another, "POST", url, json={"phase": "guide", "intent": "example"})
        assert new["strategy"].startswith("n02_add.")
    with transaction() as db:
        states = [json.loads(row[0]) for row in db.execute("SELECT payload FROM tutor_dialogues WHERE scope=?", ("N02/guide",))]
    assert sum(state.get("visited") == ["1.3"] for state in states) == 1
