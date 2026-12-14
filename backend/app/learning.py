import json
import random
from uuid import uuid4

from fastapi import HTTPException

from . import extended_math, knowledge, pedagogy, premium, premium_tutor, settings, tutor
from .content import COURSES, EXTENDED_COURSES, NUMERIA, essential, lesson_skills, tr
from .math_engine import Candidate, SKILLS, correct, hash_candidate, lesson_slots, local_candidate, render, validate_choices

BONUS_SKILLS = {
    "N01": ["n01_read", "n01_compare", "n01_place"],
    "G01": ["g01_properties", "g01_perimeter"],
    "M01": ["m01_convert", "m01_convert"],
}
ENCOURAGEMENTS = (
    tr("Tu as trouvé le bon résultat.", "You found the right result.", "وجدت النتيجة الصحيحة."),
    tr("Ta réponse est exacte. Continue !", "Your answer is correct. Keep going!", "إجابتك صحيحة. تابع!"),
    tr("Un pas de plus dans la mission !", "One more step in the mission!", "خطوة أخرى في المهمة!"),
)


def plan_for(course_id, level, kind):
    if course_id in NUMERIA:
        return [(slot["skill"], tuple(slot["allowed_operations"]))
                for slot in NUMERIA[course_id]["plans"]["bonus" if kind == "bonus" else str(level)]]
    if course_id in EXTENDED_COURSES:
        return lesson_skills(COURSES[course_id], level, kind)
    if kind == "bonus":
        return BONUS_SKILLS[course_id]
    plan = lesson_skills(COURSES[course_id], level, kind)
    if course_id == "N01":
        plan[-1] = "n01_compare"
    return plan


def recent_hashes(db, user, course):
    return {row[0] for row in db.execute(
        "SELECT content_hash FROM served WHERE user_id=? AND course=? ORDER BY rowid DESC LIMIT 30", (user, course)
    )}


def select_exercise(db, course, level, kind, skill, allowed, seen, recent, locale, semantic=None):
    if settings.SHARED_GROQ or settings.effective_mode() != "local_demo":
        rows = db.execute(
            """SELECT hash,payload FROM pool WHERE course=? AND level=? AND kind=? AND skill=?
               ORDER BY locale=? DESC, validated_at DESC, random() LIMIT 120""",
            (course, level, kind, skill, locale),
        )
        for row in rows:
            if row["hash"] in seen or row["hash"] in recent:
                continue
            proposal = Candidate.model_validate_json(row["payload"])
            if proposal.kind in allowed and premium.covered(proposal, level) and (not semantic or premium.variant(proposal) == semantic):
                return render(proposal, level, "groq_validated", kind == "bonus")
    for exclusions in (seen | recent, seen):
        for _ in range(150):
            proposal = local_candidate(skill, level, random.choice(allowed))
            if not premium.covered(proposal, level) or (semantic and premium.variant(proposal) != semantic):
                continue
            item = render(proposal, level, "algorithmic", kind == "bonus")
            if item["content_hash"] not in exclusions:
                return item
    raise HTTPException(503, "exercise_unavailable")


def mastered_level(db, user, course):
    row = db.execute("SELECT level FROM progress WHERE user_id=? AND course=?", (user, course)).fetchone()
    return row[0] if row else 0


def check_access(db, user, course, level, kind):
    if course not in COURSES:
        raise HTTPException(404, "course_unavailable")
    mastered = mastered_level(db, user, course)
    if (kind == "course" and level > mastered + 1) or (kind == "bonus" and mastered < 1):
        raise HTTPException(403, "level_locked")


def lesson_preparation(db, user, course, level, kind):
    if course not in premium.COURSE_IDS:
        return set(), set()
    slots = lesson_slots(plan_for(course, level, kind), level)
    required = premium.targets(course, level, slots)
    checked = {row[0] for row in db.execute(
        "SELECT concept FROM premium_checks WHERE user_id=? AND course=? AND version=?",
        (user, course, premium.VERSION),
    )}
    historical = mastered_level(db, user, course) >= level if kind == "course" else db.execute(
        "SELECT 1 FROM xp WHERE user_id=? AND event=?", (user, f"{course}/bonus"),
    ).fetchone()
    return required, required if historical else checked


def check_preparation(db, user, course, level, kind):
    required, checked = lesson_preparation(db, user, course, level, kind)
    if required - checked:
        raise HTTPException(409, "lesson_preparation_required")


def remember(db, user, course, exercise):
    db.execute("INSERT INTO served(user_id,course,content_hash) VALUES(?,?,?)", (user, course, exercise["content_hash"]))
    db.execute(
        """DELETE FROM served WHERE user_id=? AND course=? AND rowid NOT IN
           (SELECT rowid FROM served WHERE user_id=? AND course=? ORDER BY rowid DESC LIMIT 45)""",
        (user, course, user, course),
    )


def start(db, user, course, level, kind, locale):
    check_access(db, user, course, level, kind)
    plan = plan_for(course, level, kind)
    recent, seen = recent_hashes(db, user, course), set()
    queue = []
    for skill, allowed in lesson_slots(plan, level):
        exercise = select_exercise(db, course, level, kind, skill, allowed, seen, recent, locale)
        seen.add(exercise["content_hash"])
        queue.append({"exercise": exercise, "scored": True, "tries": 0, "assisted": False, "passed": False, "solved": False})
        remember(db, user, course, exercise)
    info = {"session_id": uuid4().hex, "course_id": course, "level": level, "kind": kind, "status": "active"}
    state = {"info": info, "queue": queue, "cursor": 0, "errors": {}, "diagnosis": None, "diagnosed": [],
             "diagnosis_history": {}, "locale": locale, "result": None}
    db.execute("INSERT INTO lessons(id,user_id,payload) VALUES(?,?,?)", (info["session_id"], user, json.dumps(state)))
    if kind == "course":
        db.execute("INSERT INTO progress(user_id,course) VALUES(?,?) ON CONFLICT DO NOTHING", (user, course))
    return info


def load(db, user, session_id):
    row = db.execute("SELECT payload FROM lessons WHERE id=? AND user_id=?", (session_id, user)).fetchone()
    if not row:
        raise HTTPException(404, "session_missing")
    state = json.loads(row[0])
    diagnosis = state.get("diagnosis")
    if diagnosis and diagnosis.get("plan") and not diagnosis.get("validated_choices"):
        tutor.adapt_diagnosis(diagnosis, diagnosis["plan"], state["info"]["level"])
    return state


def save(db, state):
    db.execute("UPDATE lessons SET payload=? WHERE id=?", (json.dumps(state), state["info"]["session_id"]))


def current(state):
    cursor, queue = state["cursor"], state["queue"]
    return queue[cursor] if cursor < len(queue) else None


def public_exercise(exercise):
    public = {key: exercise[key] for key in ("exercise_id", "skill_id", "level", "question", "answer_type", "choices", "source")}
    if exercise["visuals"]:
        public["visuals"] = exercise["visuals"]
    if exercise.get("interaction"):
        public["interaction"] = exercise["interaction"]
    return public


def next_item(state):
    item = current(state)
    if state["diagnosis"]:
        return {"action": "diagnosis", "diagnosis": state["diagnosis"]["public"], "exercise": None}
    if not item or state["result"] is not None:
        return {"action": "finish", "diagnosis": None, "exercise": None}
    return {"action": "exercise", "diagnosis": None, "exercise": public_exercise(item["exercise"])}


def hint(db, state):
    item = current(state)
    if not item or state["diagnosis"]:
        raise HTTPException(409, "no_pending_exercise")
    item["assisted"] = True
    item["hint_count"] = min(3, item.get("hint_count", 0) + 1)
    save(db, state)
    return {"hint": item["exercise"]["hint"]}


def attempt(db, state, body, response):
    sid = state["info"]["session_id"]
    previous = db.execute(
        "SELECT exercise_id,response,feedback FROM attempts WHERE lesson_id=? AND client_id=?", (sid, body.client_attempt_id)
    ).fetchone()
    if previous:
        if previous["exercise_id"] != body.exercise_id or previous["response"] != response:
            raise HTTPException(409, "attempt_conflict")
        return json.loads(previous["feedback"])
    item = current(state)
    if not item or state["diagnosis"] or item["exercise"]["exercise_id"] != body.exercise_id:
        raise HTTPException(409, "no_pending_exercise")
    exercise = item["exercise"]
    try:
        success = correct(exercise, response)
    except ValueError:
        raise HTTPException(422, "invalid_answer") from None
    item["tries"] += 1
    skill = exercise["skill_id"]
    diagnosis = None
    explanation = None
    hint_text = None
    if success:
        item["passed"] = item["tries"] == 1 and not item["assisted"]
        item["solved"] = True
        state["cursor"] += 1
        action = next_item(state)["action"]
        message = tr("Bien joué !", "Well done!", "أحسنت!")
        explanation = exercise["explanation"]
    else:
        state["errors"][skill] = state["errors"].get(skill, 0) + 1
        mistakes = state.setdefault("mistakes", {})
        mistakes[skill] = [*mistakes.get(skill, []), tutor.response_fact(exercise, response)][-3:]
        message = tr("Tu peux essayer une autre méthode.", "Try another way to solve it.", "يمكنك تجربة طريقة أخرى.")
        response_key = str(int(response)) if exercise["answer_type"] == "integer" else response
        focus = exercise.get("traps", {}).get(response_key)
        item["focus"] = focus
        rule = next((r for r in COURSES[state["info"]["course_id"]]["diagnostics"] if r["skill_id"] == skill), None)
        if rule and state["errors"][skill] >= rule["trigger_errors"] and skill not in state["diagnosed"]:
            choices = rule["choices"].copy()
            validate_choices(choices, rule["correct_choice_id"])
            random.shuffle(choices)
            if rule["correct_choice_id"] not in {choice["id"] for choice in choices[:3]}:
                chosen = next(choice for choice in choices if choice["id"] == rule["correct_choice_id"])
                choices[0], choices[-1] = chosen, choices[0]
            choices = choices[:3] + [tutor.UNKNOWN]
            diagnosis = {"diagnosis_id": uuid4().hex, "question": rule["question"], "choices": choices}
            state["diagnosis"] = {"public": diagnosis, "skill": skill, "focus": focus, "exercise_id": exercise["exercise_id"]}
            if item.get("coach_plan"):
                diagnosis = tutor.adapt_diagnosis(state["diagnosis"], item["coach_plan"], exercise["level"])["public"]
            state["diagnosed"].append(skill)
            state["cursor"] += 1
            action = "diagnosis"
            explanation = exercise["explanation"]
        elif item["tries"] >= 2:
            state["cursor"] += 1
            action = next_item(state)["action"]
            explanation = exercise["explanation"]
        else:
            action = "retry"
            hint_text = focus or exercise["hint"]
    feedback = {"correct": success, "message": message, "hint": hint_text, "explanation": explanation,
                "next_action": action, "diagnosis": diagnosis}
    if success:
        feedback["encouragement"] = ENCOURAGEMENTS[(state["cursor"] - 1) % len(ENCOURAGEMENTS)]
    save(db, state)
    db.execute("INSERT INTO attempts VALUES(?,?,?,?,?)", (sid, body.client_attempt_id, body.exercise_id, response, json.dumps(feedback)))
    return feedback


def coach_target(state, exercise_id):
    pending = state["diagnosis"]
    if pending and pending.get("exercise_id") == exercise_id:
        return state["queue"][state["cursor"] - 1]
    item = current(state)
    if not item or pending or item["exercise"]["exercise_id"] != exercise_id:
        raise HTTPException(409, "no_pending_exercise")
    return item


def coach_context(state, item):
    exercise = item["exercise"]
    context = tutor.generic_context(state["info"]["course_id"], exercise["skill_id"], exercise["level"])
    if settings.effective_mode() != "adult_demo":
        return context
    skill = exercise["skill_id"]
    errors = state.get("mistakes", {}).get(skill, [])
    expected = tutor.response_fact(exercise, exercise["answer"])
    facts = pedagogy.exercise_facts(exercise, state["locale"], expected, errors[-1] if errors else None)
    facts.pop("expected")
    excerpt = knowledge.retrieve(exercise.get("candidate"), exercise["level"], state["locale"])
    if excerpt:
        facts["knowledge"] = excerpt
    return {**context, "exercise": exercise.get("candidate"),
            "expected": expected, **facts,
            "wrong_responses": errors,
            "skill_errors": min(6, state["errors"].get(skill, 0)),
            "hints_used": item.get("hint_count", int(item["assisted"]))}


def prepare_coach(db, state, exercise_id, kind):
    item = coach_target(state, exercise_id)
    state_pending = state["diagnosis"]
    response = tutor.present(item.get("coach_plan"), item["exercise"], item.get("focus"), explain=kind == "explain")
    if state_pending:
        response["diagnosis"] = state_pending["public"]
    mode = settings.effective_mode()
    allowed = mode in {"adult_demo", "authoring"}
    worth_generating = kind == "explain" or item["tries"] or state_pending
    latest = state.get("mistakes", {}).get(item["exercise"]["skill_id"], [])
    latest = latest[-1] if latest else None
    changed_at_diagnosis = (mode == "adult_demo" and state_pending
                            and not item.get("coach_diagnosis_requested")
                            and (not item.get("coach_plan") or latest != item.get("coach_mistake")))
    first_error_after_explanation = (mode == "adult_demo" and item["tries"] == 1
                                     and latest is not None and item.get("coach_mistake") is None)
    context = None
    needs_plan = not item.get("coach_requested") or first_error_after_explanation or changed_at_diagnosis
    if allowed and worth_generating and needs_plan:
        context = coach_context(state, item)
        item["coach_requested"] = True
        item["coach_mistake"] = latest
        if state_pending:
            item["coach_diagnosis_requested"] = True
    item["assisted"] = True
    item["hint_count"] = min(3, item.get("hint_count", 0) + 1)
    save(db, state)
    return response, context


def attach_coach(db, state, exercise_id, plan):
    item = coach_target(state, exercise_id)
    exercise = item["exercise"]
    hashes = {exercise["content_hash"]}
    if plan and not any(hash_candidate(Candidate.model_validate(plan[step])) in hashes for step in tutor.STEPS):
        example = render(Candidate.model_validate(plan["example"]), exercise["level"], "groq_validated")
        if example["answer_type"] == "choice" or example["answer_type"] != exercise["answer_type"] or example["answer"] != exercise["answer"]:
            item["coach_plan"] = plan
            if state["diagnosis"]:
                tutor.adapt_diagnosis(state["diagnosis"], plan, exercise["level"])
            save(db, state)
    response = tutor.present(item.get("coach_plan"), exercise, item.get("focus"))
    if state["diagnosis"]:
        response["diagnosis"] = state["diagnosis"]["public"]
    return response


def diagnose(db, state, user, body):
    prior = state["diagnosis_history"].get(body.diagnosis_id)
    if prior:
        if prior["choice"] != body.choice_id:
            raise HTTPException(409, "diagnosis_conflict")
        return prior["result"]
    pending = state["diagnosis"]
    if not pending or pending["public"]["diagnosis_id"] != body.diagnosis_id:
        raise HTTPException(409, "no_pending_diagnosis")
    if body.choice_id not in {choice["id"] for choice in pending["public"]["choices"]}:
        raise HTTPException(422, "invalid_answer")
    info, skill = state["info"], pending["skill"]
    course = info["course_id"]
    rule = next(r for r in COURSES[course]["diagnostics"] if r["skill_id"] == skill)
    seen = {item["exercise"]["content_hash"] for item in state["queue"]}
    recent = recent_hashes(db, user, course)
    plan = pending.get("plan")
    prior_item = next(slot["exercise"] for slot in state["queue"] if slot["exercise"]["exercise_id"] == pending["exercise_id"])
    anchor = prior_item.get("candidate")
    original = Candidate.model_validate(anchor) if anchor else None
    semantic = (premium.variant(original) if original and not premium_tutor.finite_fact(original) else None)
    candidate = Candidate.model_validate(plan["practice"]) if plan else None
    if candidate and hash_candidate(candidate) not in seen | recent and (not semantic or premium.variant(candidate) == semantic):
        exercise = render(candidate, info["level"], "groq_validated", info["kind"] == "bonus")
    else:
        try:
            exercise = select_exercise(db, course, info['level'], info['kind'], skill, SKILLS[skill],
                                       seen, recent, state['locale'], semantic)
        except HTTPException as exc:
            if exc.detail != 'exercise_unavailable' or skill not in extended_math.SKILLS or not semantic:
                raise
            # Some exact variants have only a few values. Keep the skill and choose another taught variant.
            exercise = select_exercise(db, course, info['level'], info['kind'], skill, SKILLS[skill],
                                       seen, recent, state['locale'])
    state["queue"].insert(state["cursor"], {"exercise": exercise, "scored": False, "tries": 0, "assisted": True, "passed": False, "solved": False})
    state["diagnosis"] = None
    remember(db, user, course, exercise)
    focus = pending.get("focus")
    remediation = tutor.joins(focus, rule["remediation"]) if focus else rule["remediation"]
    if anchor and course in premium.COURSE_IDS:
        notes = knowledge.methods(anchor, info["level"])
        if notes:
            remediation = tutor.joins(focus, next(iter(notes.values()))) if focus else next(iter(notes.values()))
    correct_id = pending.get("correct_id", rule["correct_choice_id"])
    result = {"correct": body.choice_id == correct_id, "remediation": remediation, "next_action": "exercise"}
    if plan:
        result["remediation"] = tutor.plan_hint(plan, prior_item, pending["check_explanation"])
        result["source"] = "groq_validated"
        result["example"] = tutor.worked_example(plan, info["level"])
    state["diagnosis_history"][body.diagnosis_id] = {"choice": body.choice_id, "result": result}
    save(db, state)
    return result


def finish_details(db, state, user):
    info = state["info"]
    scored = [item for item in state["queue"] if item["scored"]]
    passed = {item["exercise"]["skill_id"] for item in scored if item["passed"]}
    course = COURSES[info["course_id"]]
    return {
        "autonomous": sum(item["passed"] for item in scored),
        "solved": sum(item["solved"] for item in scored),
        "assisted": sum(item["solved"] and item["assisted"] for item in scored),
        "total": len(scored),
        "missing_skills": [skill["label"] for skill in course["skills"] if skill["essential"] and skill["id"] not in passed],
        "mastered_level": mastered_level(db, user, info["course_id"]),
    }


def finish(db, state, user):
    if state["result"] is not None:
        return state["result"]
    if current(state) or state["diagnosis"]:
        raise HTTPException(409, "session_incomplete")
    info = state["info"]
    course = info["course_id"]
    scored = [item for item in state["queue"] if item["scored"]]
    bonus = info["kind"] == "bonus"
    solved = [item for item in scored if item["solved" if bonus else "passed"]]
    mastery = len(solved) / len(scored)
    skills = {item["exercise"]["skill_id"] for item in solved}
    completed = mastery == 1 if bonus else mastery >= 0.8 and set(essential(COURSES[course])) <= skills
    awards = []
    xp = 0
    if bonus and completed:
        reward = COURSES[course]["bonus"]["reward_id"]
        if db.execute("INSERT INTO rewards VALUES(?,?) ON CONFLICT DO NOTHING", (user, reward)).rowcount:
            awards.append(reward)
    if not bonus:
        level = info["level"] if completed else 0
        db.execute(
            """UPDATE progress SET level=CASE WHEN level < ? THEN ? ELSE level END,
               mastery=CASE WHEN mastery < ? THEN ? ELSE mastery END WHERE user_id=? AND course=?""",
            (level, level, mastery, mastery, user, course),
        )
    if completed:
        points = 35 if bonus else 20 * info["level"]
        event = f"{course}/bonus" if bonus else f"{course}/{info['level']}"
        if db.execute("INSERT INTO xp VALUES(?,?,?) ON CONFLICT DO NOTHING", (user, event, points)).rowcount:
            xp = points
    info["status"] = "finished"
    state["result"] = {"completed": completed, "mastery": mastery, "xp_awarded": xp, "new_reward_ids": awards}
    coached = max((item for item in state["queue"] if item.get("coach_plan")),
                  key=lambda item: state["errors"].get(item["exercise"]["skill_id"], 0), default=None)
    if coached:
        exercise = coached["exercise"]
        skill = exercise["skill_id"]
        practiced = [item for item in scored if item["exercise"]["skill_id"] == skill]
        count = sum(item["passed"] for item in practiced)
        summary = tutor.present(coached["coach_plan"], exercise, coached.get("focus"))
        label = next(item["label"] for item in COURSES[course]["skills"] if item["id"] == skill)
        mark = f"{count}/{len(practiced)}"
        summary["hint"] = {lang: f"{label[lang]} · {mark}. {text}" for lang, text in summary["hint"].items()}
        state["result"]["coach_summary"] = summary
    save(db, state)
    return state["result"]
