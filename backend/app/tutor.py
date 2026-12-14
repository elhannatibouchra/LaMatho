"""Groq plans a short lesson; trusted templates and arithmetic render it."""
from hashlib import sha256
from fractions import Fraction
import json
import logging
import random
from time import time

from groq import GroqError

from . import distractors, groq_meter, groq_pool, knowledge, numeria, pedagogy, premium, premium_tutor, settings
from .content import COURSES, tr
from .db import transaction
from .math_engine import Candidate, CONTEXT, PAIRS, RULES, SKILLS, UNIT_NAMES, UNITS, answer_value, converted, hash_candidate, local_candidate, number_limits, render, side_limits

VERSION = 6
CACHE_TTL = 7 * 86400
STEPS = ("example", "diagnostic", "practice")
LOGGER = logging.getLogger("lamatho.tutor")

METHODS = {
    "n01_read": {
        "read_groups": tr("Écoute le nombre par groupes, des plus grands aux plus petits.", "Listen to the number in groups, from largest to smallest.", "استمع إلى مجموعات العدد من الأكبر إلى الأصغر."),
        "read_empty": tr("Garde chaque colonne à sa place, même quand elle est vide.", "Keep each place in order, even when that place is empty.", "حافظ على ترتيب المنازل حتى عندما تكون إحداها فارغة."),
    },
    "n01_place": {
        "place_columns": tr("Repère la colonne du chiffre avant de chercher sa valeur.", "Find the digit’s column before working out its value.", "حدّد منزلة الرقم قبل حساب قيمته."),
        "place_expand": tr("Sépare le nombre en parts. Chaque part correspond à une colonne.", "Break the number into parts. Each part comes from one place.", "فكّك العدد إلى أجزاء. لكل جزء منزلة."),
    },
    "n01_compose": {
        "compose_add": tr("Réunis les parts en commençant par la plus grande.", "Put the parts together, starting with the largest.", "اجمع أجزاء العدد بدءا من الجزء الأكبر."),
        "compose_columns": tr("Place chaque part dans sa colonne et garde les colonnes vides.", "Place each part in its column and keep any empty places.", "ضع كل جزء في منزلته وحافظ على المنازل الفارغة."),
    },
    "n01_compare": {
        "compare_left": tr("Aligne les nombres et cherche le premier chiffre différent en partant de la gauche.", "Line up the numbers and find the first different digit from the left.", "حاذ الأعداد وابحث عن أول رقم مختلف بدءا من اليسار."),
        "compare_order": tr("Commence par ranger les nombres du plus petit au plus grand.", "Start by putting the numbers in order from smallest to greatest.", "ابدأ بترتيب الأعداد من الأصغر إلى الأكبر."),
    },
    "g01_properties": {
        "square_angles": tr("Comme avec le coin d’une feuille, vérifie les angles de la figure.", "Check the corners as if you were using the corner of a sheet of paper.", "تحقق من الزوايا كما لو كنت تستعمل ركن ورقة."),
        "square_equal": tr("Compare les longueurs des côtés avant de conclure.", "Compare the lengths of the sides before deciding.", "قارن أطوال الأضلاع قبل أن تقرر."),
        "square_turn": tr("Imagine que tu tournes la figure. Vérifie ce qui reste pareil.", "Imagine turning the shape. Check what stays the same.", "تخيّل أنك تدير الشكل. لاحظ ما يبقى كما هو."),
    },
    "g01_perimeter": {
        "trace_edges": tr("Imagine que tu parcours le bord de la figure, côté après côté.", "Imagine following the edge of the shape, one side at a time.", "تخيّل أنك تتبع حدود الشكل ضلعا بعد ضلع."),
        "equal_lengths": tr("Repère les longueurs qui se répètent quand tu fais le tour.", "Look for repeating lengths as you travel around the shape.", "ابحث عن الأطوال المتكررة وأنت تتبع المحيط."),
    },
    "m01_convert": {
        "unit_direction": tr("Compare la taille des deux unités pour choisir dans quel sens convertir.", "Compare the size of the two units to decide which way to convert.", "قارن حجم الوحدتين لتحدد اتجاه التحويل."),
        "unit_grouping": tr("Imagine des morceaux de même taille. Regroupe-les pour retrouver la longueur demandée.", "Imagine equal pieces. Group them to find the length in the requested unit.", "تخيّل قطعا متساوية. جمّعها لإيجاد الطول بالوحدة المطلوبة."),
    },
}
ENCOURAGEMENTS = {
    "one_step": tr("Prends une étape à la fois.", "Take it one step at a time.", "خذ الأمر خطوة خطوة."),
    "check": tr("Tu peux vérifier ton idée avec un autre exemple.", "You can check your idea with another example.", "يمكنك التحقق من فكرتك بمثال آخر."),
}
METHODS.update({
    skill: {"use_model": numeria.lesson_hint(kinds[0]),
            "check_steps": tr("Fais une étape à la fois, puis vérifie avec le dessin ou l’écriture du calcul.",
                              "Take one step at a time, then check with the picture or the written calculation.",
                              "أنجز خطوة واحدة في كل مرة، ثم تحقق باستعمال الرسم أو كتابة العملية.")}
    for skill, kinds in numeria.SKILLS.items()
})

LOCAL_ENCOURAGEMENT = tr("Essayons une autre façon de voir le problème.", "Let’s look at the problem another way.", "لنجرب طريقة أخرى لفهم المسألة.")
UNKNOWN = {"id": "unknown", "label": tr("Je ne sais pas", "I’m not sure", "لا أعرف")}


def response_fact(exercise, value):
    if exercise["answer_type"] == "choice":
        if exercise.get("skill_id") in numeria.SKILLS and value in numeria.SIGNS:
            return value
        figure = exercise.get("visuals", {}).get(value)
        return figure["shape"] if figure else "choice"
    if exercise["answer_type"] in {"decimal", "fraction"}:
        try:
            number = answer_value(exercise["answer_type"], value)
        except ValueError:
            return "out_of_range"
        if isinstance(number, Fraction):
            return str(number) if number.numerator <= 999 and number.denominator <= 999 else "out_of_range"
        return numeria.decimal_text(number) if number <= 9999 else "out_of_range"
    # A numeric entry outside the lesson domain could be an identifier.
    if value and value.isascii() and value.isdigit() and 0 <= int(value) <= 999999:
        return int(value)
    return "out_of_range"


def generic_context(course, skill, level):
    return {"course": course, "skill": skill, "level": level}


def methods_for(context):
    skill = context["skill"]
    offered = METHODS[skill]
    wrong = context.get("wrong_responses", [])
    latest = wrong[-1] if wrong else None
    if skill == "g01_properties" and latest in ("rhombus", "rectangle"):
        selected = "square_angles" if latest == "rhombus" else "square_equal"
        return (selected, "square_turn")
    return tuple(offered)


def step_operations(context, step):
    skill = context["skill"]
    current = (context.get("exercise") or {}).get("kind")
    if skill == "g01_properties":
        if step == "example":
            return ("angles", "equal", "vertices") if context.get("expected") != 4 else ("identify",)
        if step == "diagnostic":
            return ("sides",) if current == "identify" else ("angles", "equal", "sides", "vertices")
        if current == "identify":
            return ("identify",)
        return ("identify", "angles", "equal", "sides", "vertices")
    if current in SKILLS[skill]:
        return (current,)
    return SKILLS[skill]


def conversion_options(context, step):
    level = context["level"]
    current = (context.get("exercise") or {}).get("values")
    options = {}
    pairs = list(PAIRS[level - 1])
    if current:
        pair = tuple(UNIT_NAMES[index] for index in current[1:])
        if pair in pairs:
            pairs = [pair]
    for origin, target in pairs:
        scale = max(1, UNITS[target] // UNITS[origin])
        for factor in range(STEPS.index(step) + 1, 28, len(STEPS)):
            values = [factor * scale, UNIT_NAMES.index(origin), UNIT_NAMES.index(target)]
            if values == current:
                continue
            try:
                _, _, result = converted(values, level)
            except ValueError:
                continue
            if step == "example" and result == context.get("expected"):
                continue
            options[f"{values[0]} {origin} → {target}"] = values
            if len(options) >= 9:
                return options
    return options


def numeria_activities(context):
    skill, level = context["skill"], context["level"]
    rng = random.Random(json.dumps(context, sort_keys=True))
    current = context.get("exercise")
    seen = {hash_candidate(Candidate.model_validate(current))} if current else set()
    anchor = Candidate.model_validate(context["exercise"]) if context.get("exercise") and skill in premium.SKILL_COURSE else None
    activities = {}
    for step in STEPS:
        options = {}
        for _ in range(80):
            kind = rng.choice(SKILLS[skill])
            values = numeria.local_values(kind, level, rng)
            candidate = Candidate(skill=skill, kind=kind, values=values, context=0)
            if anchor and premium.variant(candidate) != premium.variant(anchor):
                continue
            key = hash_candidate(candidate)
            if key in seen:
                continue
            exercise = numeria.render(kind, values, level, 0)
            if step == "example" and exercise["answer_type"] != "choice" and response_fact(
                    exercise, exercise["answer"]) == context.get("expected"):
                continue
            seen.add(key)
            options[f"{kind}: {', '.join(map(str, values))}"] = candidate.model_dump()
            if len(options) == 6:
                break
        if not options:
            raise ValueError("no distinct tutoring candidates")
        activities[step] = options
    return activities


def plan_schema(context):
    skill, level = context["skill"], context["level"]
    if skill in numeria.SKILLS:
        activities = {step: groq_pool.closed({
            "activity": groq_pool.enum(options),
            "context": {"type": "integer", "enum": list(range(len(CONTEXT)))},
        }) for step, options in numeria_activities(context).items()}
        return groq_pool.closed({"method": groq_pool.enum(methods_for(context)),
                                 "encouragement": groq_pool.enum(ENCOURAGEMENTS), **activities})
    if skill == "m01_convert":
        activities = {step: groq_pool.closed({
            "conversion": groq_pool.enum(conversion_options(context, step)),
            "context": {"type": "integer", "enum": list(range(len(CONTEXT)))},
        }) for step in STEPS}
        return groq_pool.closed({"method": groq_pool.enum(methods_for(context)),
                                 "encouragement": groq_pool.enum(ENCOURAGEMENTS), **activities})
    current = context.get("exercise")
    alternate = None
    if skill == "g01_properties" and current:
        alternate = [index for index in range(len(CONTEXT)) if index != current["context"]]
    return groq_pool.closed({
        "method": groq_pool.enum(methods_for(context)),
        "encouragement": groq_pool.enum(ENCOURAGEMENTS),
        **{step: groq_pool.candidate_schema(skill, level, step_operations(context, step), alternate)
           for step in STEPS},
    })


def valid_plan(raw, context):
    if not isinstance(raw, dict) or set(raw) != {"method", "encouragement", *STEPS}:
        raise ValueError("unexpected tutoring fields")
    method, encouragement = raw["method"], raw["encouragement"]
    if not isinstance(method, str) or not isinstance(encouragement, str):
        raise ValueError("unexpected tutoring method")
    if method not in methods_for(context) or encouragement not in ENCOURAGEMENTS:
        raise ValueError("unknown tutoring method")
    skill, level = context["skill"], context["level"]
    hashes = set()
    anchor = None
    if context.get("exercise"):
        anchor = Candidate.model_validate(context["exercise"])
        hashes.add(hash_candidate(anchor))
    validated = {}
    numeria_options = numeria_activities(context) if skill in numeria.SKILLS else {}
    for step in STEPS:
        activity = raw[step]
        if numeria_options:
            if not isinstance(activity, dict) or set(activity) != {"activity", "context"}:
                raise ValueError("unexpected tutoring activity fields")
            selection = activity["activity"]
            if not isinstance(selection, str) or selection not in numeria_options[step]:
                raise ValueError("activity outside allowed choices")
            activity = {**numeria_options[step][selection], "context": activity["context"]}
        if skill == "m01_convert":
            if not isinstance(activity, dict) or set(activity) != {"conversion", "context"}:
                raise ValueError("unexpected conversion fields")
            selection = activity["conversion"]
            options = conversion_options(context, step)
            if not isinstance(selection, str) or selection not in options:
                raise ValueError("conversion outside allowed choices")
            activity = {"skill": skill, "kind": "convert", "values": options[selection], "context": activity["context"]}
        item = groq_pool.parse_candidate(activity)
        if item.skill != skill or item.kind not in step_operations(context, step) or not premium.covered(item, level):
            raise ValueError("proposal does not address this skill")
        if anchor and skill != "g01_properties" and premium.variant(item) != premium.variant(anchor):
            raise ValueError("proposal does not address this variant")
        exercise = render(item, level, "groq_validated")
        if exercise["content_hash"] in hashes:
            raise ValueError("repeated intervention exercise")
        if (step == "example" and exercise["answer_type"] != "choice"
                and context.get("expected") == response_fact(exercise, exercise["answer"])):
            raise ValueError("worked example would reveal the current answer")
        hashes.add(exercise["content_hash"])
        validated[step] = item.model_dump()
    return {"method": method, "encouragement": encouragement, **validated}


def prompt_context(context):
    level = context["level"]
    skill = context["skill"]
    formats = {kind: RULES[kind] for kind in SKILLS[skill]}
    context = {key: value for key, value in context.items() if key != "expected"}
    if skill.startswith("n01_"):
        context["number_range"] = number_limits(level)
    if skill == "g01_perimeter":
        context["side_cm_range"] = side_limits(level)
    return {**context, "formats": formats}


def compact_options(context):
    skill, level = context["skill"], context["level"]
    current = Candidate.model_validate(context["exercise"]) if context.get("exercise") else None
    seen = {hash_candidate(current)} if current else set()
    numeric = numeria_activities(context) if skill in numeria.SKILLS else {}
    options = {}
    for step in STEPS:
        if numeric:
            choices = [{"activity": key, "context": value["context"]} for key, value in numeric[step].items()][:3]
        elif skill == "m01_convert":
            choices = [{"conversion": key, "context": index % len(CONTEXT)}
                       for index, key in enumerate(conversion_options(context, step))][:3]
        else:
            choices = []
            for _ in range(120):
                candidate = local_candidate(skill, level, random.choice(step_operations(context, step)))
                signature = hash_candidate(candidate)
                if signature in seen:
                    continue
                item = render(candidate, level, "algorithmic")
                if step == "example" and item["answer_type"] != "choice" and response_fact(
                    item, item["answer"]
                ) == context.get("expected"):
                    continue
                seen.add(signature)
                encoded = candidate.model_dump()
                if skill == "g01_properties":
                    del encoded["values"]
                elif skill == "g01_perimeter":
                    encoded["side_cm"] = encoded.pop("values")[0]
                choices.append(encoded)
                if len(choices) == 3:
                    break
        if not choices:
            raise ValueError("no distinct tutoring candidates")
        options[step] = choices
    return options


def expand_plan(proposal, activities):
    if not isinstance(proposal, dict) or set(proposal) != {"method", "encouragement", *STEPS}:
        raise ValueError("unexpected tutoring fields")
    full = dict(proposal)
    for step in STEPS:
        index = proposal[step]
        if type(index) is not int or not 0 <= index < len(activities[step]):
            raise ValueError("activity outside allowed choices")
        full[step] = activities[step][index]
    return full


def get_plan(context, generate):
    if context['skill'] in premium.extended_math.SKILLS:
        # The Premium companion owns the structured selection for these skills.
        return None
    key = sha256(json.dumps([VERSION, settings.GROQ_MODEL, context], sort_keys=True).encode()).hexdigest()
    now = int(time())
    with transaction() as db:
        row = db.execute("SELECT payload FROM tutor_plans WHERE key=? AND validated_at>=?", (key, now - CACHE_TTL)).fetchone()
    if row:
        return json.loads(row[0])
    if not generate or not settings.groq_allowed():
        return None
    if not groq_pool.reserve(f"tutor/{key}", 30):
        groq_meter.fallback("tutor_plan", "blocked_or_cooldown")
        return None
    proposal = None
    try:
        options = compact_options(context)
        schema = groq_pool.closed({
            "method": groq_pool.enum(methods_for(context)), "encouragement": groq_pool.enum(ENCOURAGEMENTS),
            **{step: {"type": "integer", "enum": list(range(len(choices)))} for step, choices in options.items()},
        })
        proposal = groq_pool.structured_call(
            "tutor_plan", schema,
            "Plan a short mathematics intervention for a fictional learner. Choose a method for the current "
            "mistake and one zero-based option for each stage: worked example, diagnostic, and practice. "
            "Prefer a simple first example and a practice activity that checks the same operation. "
            "Call the specified function with that plan. Do not provide answers, prose or personal information.",
            prompt_context(context) | {"options": options}, 480,
        )
        plan = valid_plan(expand_plan(proposal, options), context)
    except (GroqError, ValueError, TypeError, KeyError, IndexError) as exc:
        reason = str(exc) if type(exc) in {ValueError, groq_meter.BudgetExhausted} else ""
        safe_reasons = {"repeated intervention exercise", "worked example would reveal the current answer",
                        "wrong number of parameters", "invalid place", "empty decomposition", "ambiguous comparison",
                        "incompatible unit pair", "expected exact integer conversion", "out of range",
                        "unexpected conversion fields", "conversion outside allowed choices"}
        label = reason if reason in safe_reasons or isinstance(exc, groq_meter.BudgetExhausted) else type(exc).__name__
        groq_meter.validated(proposal, 0, 1, label)
        groq_meter.fallback("tutor_plan", label)
        LOGGER.info("Tutor fallback (%s)", reason if reason in safe_reasons else type(exc).__name__)
        return None
    groq_meter.validated(proposal, 1)
    with transaction(write=True) as db:
        db.execute("DELETE FROM tutor_plans WHERE validated_at<?", (now - CACHE_TTL,))
        db.execute("""INSERT INTO tutor_plans VALUES(?,?,?) ON CONFLICT(key) DO UPDATE
                      SET payload=excluded.payload, validated_at=excluded.validated_at""", (key, json.dumps(plan), now))
    LOGGER.info("Tutor plan validated")
    return plan


def joins(first, second):
    return {lang: f"{first[lang]} {second[lang]}" for lang in first}


def worked_example(plan, level, source="groq_validated"):
    candidate = Candidate.model_validate(plan["example"])
    item = render(candidate, level, source)
    example = {key: item[key] for key in ("question", "explanation")}
    if item.get("interaction"):
        example["interaction"] = item["interaction"]
    if item.get("visuals"):
        example["figures"] = item["visuals"]
        example["solution_choice"] = item["answer"]
    sheet = premium.sheet_for(candidate, level)
    if sheet:
        eligible = sheet["methods"]
        method_index = list(METHODS[candidate.skill]).index(plan["method"]) if plan.get("method") else 0
        example["steps"] = premium_tutor.method_views(candidate, level, eligible[method_index % len(eligible)]["id"])
    return example


def present(plan, item, focus=None, explain=False):
    if not plan:
        view = {"source": "local", "hint": focus or item["hint"], "encouragement": LOCAL_ENCOURAGEMENT}
        if explain:
            context = {"skill": item["skill_id"], "exercise": item.get("candidate"), "expected": response_fact(item, item["answer"])}
            options = step_operations(context, "example")
            anchor = Candidate.model_validate(item["candidate"])
            for _ in range(15):
                candidate = local_candidate(item["skill_id"], item["level"], random.choice(options))
                if hash_candidate(candidate) == item["content_hash"]:
                    continue
                if anchor.skill != "g01_properties" and premium.variant(candidate) != premium.variant(anchor):
                    continue
                example = render(candidate, item["level"], "algorithmic")
                if item["answer_type"] == example["answer_type"] != "choice" and example["answer"] == item["answer"]:
                    continue
                view["example"] = worked_example({"example": candidate.model_dump()}, item["level"], "algorithmic")
                break
        return view
    return {"source": "groq_validated", "hint": plan_hint(plan, item, focus),
            "encouragement": ENCOURAGEMENTS[plan["encouragement"]],
            "example": worked_example(plan, item["level"])}


def plan_hint(plan, item, focus=None):
    hint = METHODS[item["skill_id"]][plan["method"]]
    notes = knowledge.methods(item["candidate"], item["level"]) or {}
    if notes:
        alternatives = tuple(notes.values())
        method_index = tuple(METHODS[item["skill_id"]]).index(plan["method"])
        hint = alternatives[method_index % len(alternatives)]
    if item["skill_id"] == "n01_compare":
        hint = pedagogy.ORDER_METHODS["place_order" if plan["method"] == "compare_left" else "progressive_order"]
    return joins(focus, hint) if focus else hint


def adapt_diagnosis(pending, plan, level):
    candidate = Candidate.model_validate(plan["diagnostic"])
    item = render(candidate, level, "groq_validated")
    choices, correct_id = distractors.for_diagnosis(item, pending["public"]["diagnosis_id"])
    public = {"diagnosis_id": pending["public"]["diagnosis_id"], "question": item["question"],
              "choices": [*choices, UNKNOWN], "source": "groq_validated"}
    if item["visuals"]:
        public["visuals"] = item["visuals"]
    pending.update(public=public, correct_id=correct_id, plan=plan, check_explanation=item["explanation"],
                   candidate=item["candidate"], validated_choices=True)
    return pending


def author_contexts(course_ids, level):
    for course in course_ids:
        for skill in COURSES[course]["skills"]:
            yield generic_context(course, skill["id"], level)
