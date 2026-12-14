"""Controlled teaching examples and a local, off-score checkpoint sequence."""
from uuid import uuid4

from fastapi import HTTPException

from . import extended_math, pilot_lessons, premium, premium_numeria
from .premium_numeria import column_visual
from .content import tr
from .math_engine import Candidate, UNIT_LADDER, UNIT_NAMES, UNITS, correct, fill, hash_candidate, local_candidate, normalize_response


def method_views(candidate, level, method):
    if candidate.skill in extended_math.SKILLS:
        sheet = premium.sheet_for(candidate, level)
        entry = next(entry for entry in sheet['methods'] if entry['id'] == method)
        item = premium.stable_exercise(candidate, level)
        visual = {**item['interaction'], 'method': method.rsplit('.', 1)[-1]}
        solution = {**visual, 'focus': True, 'settled': True}
        if candidate.kind == 'unit_convert':
            solution['value_after'] = int(item['answer'])
        return [{'text': entry['explanation'], 'visual': visual},
                {'text': item['hint'], 'visual': {**visual, 'focus': True}},
                {'text': item['explanation'], 'visual': solution, 'equation': item['explanation']['en']
                 if item['answer_type'] == 'integer' else None}]
    if candidate.skill in premium_numeria.SKILLS:
        sheet = premium.sheet_for(candidate, level)
        explanation = next(entry["explanation"] for entry in sheet["methods"] if entry["id"] == method)
        item = premium.stable_exercise(candidate, level)
        opening, checkpoints = premium_numeria.topic_steps(candidate, item, method, explanation)
        return [opening, *(stage for _, _, stage in checkpoints)]
    name = method.rsplit(".", 1)[-1]
    data = candidate.model_dump()
    concept = pilot_lessons.concept_for(data, level)
    stages = concept["stages"]
    if candidate.kind in {"add", "subtract"}:
        if name in {"jumps", "count_up"}:
            return pilot_lessons.jump_trace(candidate.kind, *candidate.values)
        trace = column_visual(candidate)
        if name in {"columns", "exchange_columns"}:
            return [{**stage, "visual": {**trace, "visible_step": i - 1}} for i, stage in enumerate(stages)]
        for i, stage in enumerate(stages[1:-1]):
            state = trace["states"][i]
            stage["visual"] = {"kind": "teaching_bundles", "operation": candidate.kind,
                               "quantity": state["x"] + state["y"] + state["carry_in"] if candidate.kind == "add" else state["x"],
                               "remaining": state["digit"], "place": state["place"], "group": state["carry_out"]}
    elif candidate.kind == "convert":
        amount, origin, target = candidate.values
        left, right = UNIT_NAMES[origin], UNIT_NAMES[target]
        if name == "segments":
            for stage in stages:
                stage["visual"] = {**stage["visual"], "kind": "teaching_segments"}
        elif name == "factor":
            larger, smaller = sorted((left, right), key=UNITS.get, reverse=True)
            factor = UNITS[larger] // UNITS[smaller]
            operator = "×" if left == larger else "÷"
            stages = [{"text": tr("Écris d’abord la relation pour une seule grande unité.",
                                  "First write the relation for one larger unit.",
                                  "اكتب أولًا العلاقة لوحدة كبيرة واحدة."),
                       "visual": {"kind": "teaching_factor", "larger": larger, "smaller": smaller, "factor": factor},
                       "equation": f"1 {larger} = {factor} {smaller}"},
                      {"text": tr("Applique ce facteur, puis vérifie dans le sens inverse.",
                                  "Apply this factor, then check in the reverse direction.",
                                  "استعمل هذا العامل ثم تحقّق في الاتجاه المعاكس."),
                       "equation": f"{amount} {operator} {factor}", "verification": stages[-1]["verification"]}]
    elif candidate.skill == "g01_properties":
        if name == "corner":
            stages = [stages[1], stages[0], stages[2]]
        elif name == "rotate":
            stages = [stages[2], stages[0], stages[1]]
        else:
            stages = [stages[0], {**stages[1], "visual": {"kind": "teaching_shapes"}}, stages[2]]
    elif candidate.kind == "perimeter":
        side = candidate.values[0]
        stages = [{**stage, "visual": {"kind": "teaching_perimeter", "side": side, "method": name}} for stage in stages]
        if name == "pairs":
            stages[-1]["equation"] = f"({side} + {side}) + ({side} + {side}) = {4 * side} cm"
        elif name == "ribbon":
            stages[0]["text"] = tr("Déplie le tour du carré en 4 morceaux de ruban égaux.",
                                   "Unfold the boundary into 4 equal pieces of ribbon.",
                                   "افرد محيط المربع في 4 قطع متساوية من الشريط.")
    return stages


def signature(candidate):
    return candidate.kind if candidate.skill == "g01_properties" else hash_candidate(candidate)


def finite_fact(candidate):
    return (candidate.skill == 'g01_properties'
            or candidate.kind == 'shape_property' and (not candidate.skill.startswith('g05') or candidate.values[-1] == 1))


def choices(context, history, current):
    level, skill, course, intent = (context[key] for key in ("level", "skill", "course", "intent"))
    if current and current.get("candidate"):
        seed = Candidate.model_validate(current["candidate"])
    else:
        seed = next(example for (cid, key), (_, example, _) in premium.load()[1].items()
                    if cid == course and key.startswith(f"{level}.") and example.skill == skill)
    key = (course, context["concept_id"]) if context.get("concept_id") else premium.matching_card(seed, level)
    if not key:
        raise ValueError("Invalid Premium tutor variant")
    _, given, practice = premium.card(*key)
    sheet = premium.sheet_for(seed, level)
    methods = {method["id"]: method for method in sheet["methods"] if seed.kind in method["conditions"]["operations"]
               and level in method["conditions"]["levels"]}
    semantic = premium.variant(seed)
    previous = [entry for entry in history if entry.get("semantic") == semantic and entry["style"] in methods]
    used = [entry["style"] for entry in previous]
    used_representations = {methods[method]["representation"] for method in used}
    fresh = [method for method in methods if method not in used]
    if intent in {"another", "explain", "simple"} and used:
        different = [method for method in fresh if methods[method]["representation"] not in used_representations]
        fresh = different or [method for method in fresh if methods[method]["representation"] != methods[used[-1]]["representation"]] or fresh
    eligible = fresh or sorted(methods, key=lambda method: max(i for i, value in enumerate(used) if value == method))[:1]
    seen = {entry["signature"] for entry in previous}
    finite = finite_fact(seed)
    if intent in {"hint", "step", "prerequisite", "summary", "why"}:
        return key, semantic, methods, eligible, [], finite
    same_lesson_example = intent in {"steps", "explain", "simple"} and context.get("concept_id") and not previous
    options = [given] if finite or same_lesson_example else []
    if not options:
        expected = current["answer"] if current and current["answer_type"] != "choice" else None
        for candidate in (given, practice, *(local_candidate(seed.skill, level, seed.kind) for _ in range(100))):
            if premium.variant(candidate) != semantic or signature(candidate) in seen | {signature(seed)}:
                continue
            example = premium.stable_exercise(candidate, level)
            if example["answer"] == expected:
                continue
            options.append(candidate)
            seen.add(signature(candidate))
            if len(options) == 5:
                break
    recent_errors = any(not attempt["correct"] and attempt["skill"] == skill for attempt in context.get("practice", [])[-3:])
    if intent == "simple" or (context.get("errors") or recent_errors) and intent in {"question", "practice", "example", "another"}:
        options.sort(key=lambda value: sum(value.values))
    return key, semantic, methods, eligible, options, finite


def question(item, prompt, expected, hint):
    return {**item, "exercise_id": uuid4().hex, "question": prompt, "answer": str(expected),
            "answer_type": "integer", "hint": hint, "choices": [], "visuals": {}, "interaction": None}


def jump_checkpoints(candidate, item, stages, hint):
    a, b = candidate.values
    start = a if candidate.kind == "add" else b
    opening = {"text": hint, "visual": {"kind": "teaching_jump_start", "start": start}}
    points = []
    for stage in stages[:-1]:
        jump = stage["visual"]
        prompt = fill(tr("Tu pars de {start} et avances de {jump}. Où arrives-tu ?",
                         "You start at {start} and move forward {jump}. Where do you land?",
                         "تبدأ من {start} وتتقدم بمقدار {jump}. إلى أين تصل؟"),
                      start=jump["start"], jump=jump["jump"])
        points.append({"question": question(item, prompt, jump["finish"], hint), "after": stage})
    if candidate.kind == "subtract":
        prompt = fill(tr("Quelle distance as-tu parcourue entre {b} et {a} ?",
                         "How far did you travel from {b} to {a}?",
                         "ما المسافة التي قطعتها من {b} إلى {a}؟"), a=a, b=b)
        points.append({"question": question(item, prompt, a - b, hint), "after": stages[-1]})
    return opening, points


def factor_checkpoints(candidate, item, stages, hint):
    amount, origin, target = candidate.values
    relation = stages[0]["visual"]
    prompt = fill(tr("Combien de {small} dans 1 {large} ?", "How many {small} in 1 {large}?",
                     "كم {small} في 1 {large}؟"), small=relation["smaller"], large=relation["larger"])
    result = amount * UNITS[UNIT_NAMES[origin]] // UNITS[UNIT_NAMES[target]]
    calculation = fill(tr("Calcule {expression}.", "Work out {expression}.", "احسب {expression}."),
                       expression=stages[1]["equation"])
    return {"text": hint}, [{"question": question(item, prompt, relation["factor"], hint), "after": stages[0]},
                            {"question": question(item, calculation, result, hint), "after": stages[1]}]


def checkpoints(key, candidate, level, method, methods, source, current=None, support="step"):
    """A private queue. Only the active question and the last unlocked step leave the server."""
    _, _, practice = premium.card(*key)
    authored = premium.load()[4][key]
    item = premium.stable_exercise(candidate, level)
    stages = method_views(candidate, level, method)
    same = candidate == premium.card(*key)[1]
    opening = stages[0]
    points = []
    hint = methods[method]["explanation"]
    extension = candidate.skill in extended_math.SKILLS
    finite = finite_fact(candidate)
    if extension:
        points.append({'question': {**item, 'hint': item['hint']}, 'after': stages[-1]})
    elif candidate.skill in premium_numeria.SKILLS:
        opening, new_points = premium_numeria.topic_steps(candidate, item, method, hint)
        points = [{"question": question(item, prompt, expected, hint), "after": after}
                  for prompt, expected, after in new_points]
    elif method.endswith((".jumps", ".count_up")):
        opening, points = jump_checkpoints(candidate, item, stages, hint)
    elif method.endswith(".factor"):
        opening, points = factor_checkpoints(candidate, item, stages, hint)
    elif candidate.kind in {"add", "subtract"}:
        trace = column_visual(candidate)
        for i, state in enumerate(trace["states"]):
            x, y = state["x"], state["y"]
            incoming = state["carry_in"]
            a = x + incoming if candidate.kind == "add" else x
            sign = " + " if candidate.kind == "add" else " − "
            prompt = fill(tr("Combien font {exp} dans cette colonne ?", "What is {exp} in this column?",
                             "كم يساوي {exp} في هذه المنزلة؟"), exp=f"{a}{sign}{y}")
            expected = a + y if candidate.kind == "add" else a - y
            if state["transfers"]:
                exchange = fill(tr("Tu avais {n} ici. Après avoir ouvert un groupe de 10, combien en as-tu dans cette colonne ?",
                                   "There were {n} here. After opening a group of 10, how many are in this column?",
                                   "كان لديك {n} هنا. بعد فتح مجموعة من 10، كم صار في هذه المنزلة؟"),
                                n=state["left_before"][i])
                exchange_state = {**state, "digit": None, "result_digits": state["result_digits"][:-1]}
                view = {"text": hint, "visual": {**trace, "visible_step": i,
                                                "states": [*trace["states"][:i], exchange_state, *trace["states"][i + 1:]]}}
                points.append({"question": question(item, exchange, x, hint), "after": view})
            elif i == 0 and same:
                first = authored["checkpoint"]
                prompt, expected = first["question"], first["expected"]
            after = stages[-1] if i + 1 == len(trace["states"]) else stages[min(i + 1, len(stages) - 1)]
            points.append({"question": question(item, prompt, expected, hint), "after": after})
    elif candidate.kind == "convert":
        reads = pilot_lessons.conversion_trace(candidate.values[0], UNIT_NAMES[candidate.values[1]], UNIT_NAMES[candidate.values[2]])
        first = authored["checkpoint"]
        start, target = reads[0]["visual"]["from"], reads[0]["visual"]["to"]
        prompt = first["question"] if same else fill(
            tr("Par combien changes-tu le nombre au passage de {a} à {b} ?", "What factor do you use from {a} to {b}?",
               "ما العامل المستعمل للانتقال من {a} إلى {b}؟"), a=start, b=target)
        points.append({"question": question(item, prompt, 10, hint), "after": stages[0]})
        for i, stage in enumerate(reads):
            equality, amount = stage["equation"].split(" → ")
            converted = amount.split()[0]
            prompt = fill(tr("Fais le calcul {equation}. Quel nombre obtiens-tu ?", "Work out {equation}. What number do you get?",
                             "احسب {equation}. ما العدد الناتج؟"), equation=equality)
            points.append({"question": question(item, prompt, converted, hint), "after": stages[min(i + 1, len(stages) - 1)]})
        opening = {"text": hint, "visual": {"kind": "unit_ladder", "units": UNIT_LADDER,
                                          "from": UNIT_NAMES[candidate.values[1]], "to": UNIT_NAMES[candidate.values[2]]}}
    else:
        first = authored["checkpoint"]
        points.append({"question": question(item, first["question"], first["expected"], hint), "after": stages[-1]})
    if not finite:
        forbidden = {signature(candidate)}
        if current:
            forbidden.add(signature(Candidate.model_validate(current["candidate"])))
        for option in (practice, premium.card(*key)[1],
                       *(local_candidate(candidate.skill, level, candidate.kind) for _ in range(150))):
            if signature(option) not in forbidden and premium.variant(option) == premium.variant(candidate):
                practice = option
                break
        else:
            return None
    if not extension or not finite:
        final_question = premium.stable_exercise(practice, level)
        final_question["hint"] = hint
        points.append({"question": final_question, "after": {"text": final_question["explanation"]}})
    alternatives = []
    for key_id, data in methods.items():
        if key_id == method:
            continue
        visual = None
        if extension:
            alternatives.append(method_views(candidate, level, key_id)[0])
            continue
        if candidate.skill in premium_numeria.SKILLS:
            alternatives.append(premium_numeria.topic_steps(candidate, item, key_id, data["explanation"])[0])
            continue
        if candidate.kind in {"add", "subtract"}:
            a, b = candidate.values
            if key_id.endswith((".bundles", ".unbundle")):
                visual = {"kind": "teaching_counts", "values": [a % 10, b % 10]}
            elif key_id.endswith((".jumps", ".count_up")):
                visual = {"kind": "teaching_jump_start", "start": a if candidate.kind == "add" else b}
            else:
                visual = column_visual(candidate)
        elif candidate.kind == "convert":
            _, origin, target = candidate.values
            visual = {"kind": "teaching_segments" if key_id.endswith(".segments") else "unit_ladder",
                      "units": UNIT_LADDER, "from": UNIT_NAMES[origin], "to": UNIT_NAMES[target]}
        elif candidate.skill == "g01_properties":
            visual = {"kind": "teaching_shapes"} if key_id.endswith(".trace") else {"kind": "turn_square", "angle": 45}
        else:
            visual = {"kind": "teaching_perimeter", "side": candidate.values[0], "method": key_id.rsplit(".", 1)[-1]}
        alternatives.append({"text": data["explanation"], "visual": visual})
    if support == "reason":
        concept = premium.card(*key)[0]
        opening = {**opening, "text": premium.PLAIN_INTRODUCTIONS.get(concept["variant"], concept["introduction"])}
    return {"index": 0, "points": points, "shown": opening, "method": method, "source": source, "tries": 0,
            "support": support,
            "other_methods": alternatives,
            "review": finite}


def safe_stage(stage):
    if "visual" not in stage:
        return stage
    visual = stage["visual"]
    if visual["kind"] == "multiplication_columns" and "visible" in visual:
        return {**stage, "visual": {key: value if key != "rows" else value[:visual["visible"]]
                                   for key, value in visual.items() if key != "result"}}
    if visual["kind"] in {"fraction_pair", "fraction_line"} and not visual.get("common"):
        return {**stage, "visual": {key: value for key, value in visual.items() if not key.startswith("common_")}}
    if visual.get("trace_version") != 2:
        return stage
    shown = max(0, visual["visible_step"] + 1)
    ready = []
    for i, state in enumerate(visual["states"]):
        ready.append(state if i < shown else {**state, "left_after": state["left_before"], "transfers": [],
                                              "carry_in": 0, "carry_out": 0, "digit": None, "result_digits": []})
    first = visual["states"][0]
    for i in range(shown, len(ready)):
        ready[i] = {**first, "index": i, "left_after": first["left_before"], "transfers": [],
                    "carry_in": 0, "carry_out": 0, "digit": None, "result_digits": []}
    return {**stage, "visual": {**visual, "states": ready}}


def guided_view(state):
    from .learning import public_exercise

    index = state["index"]
    return {"source": state["source"], "hint": state["shown"]["text"], "strategy": state["method"],
            "question": public_exercise(state["points"][index]["question"]) if index < len(state["points"]) else None,
            "guided": {"stage": safe_stage(state["shown"]), "step": index + 1, "total": len(state["points"]),
                       "done": index == len(state["points"]), "review": state["review"]}}


def answer(state, exercise_id, response):
    index = state["index"]
    if index >= len(state["points"]) or state["points"][index]["question"]["exercise_id"] != exercise_id:
        raise HTTPException(409, "no_pending_exercise")
    point = state["points"][index]
    try:
        passed = correct(point["question"], normalize_response(response))
    except ValueError:
        raise HTTPException(422, "invalid_answer") from None
    if passed:
        state["index"] += 1
        state["tries"] = 0
        state["shown"] = point["after"]
    else:
        state["tries"] += 1
    turn = guided_view(state)
    alternatives = state["other_methods"]
    first_switch = 1 if state.get("support") == "model" else 2
    help_stage = alternatives[(state["tries"] - first_switch) % len(alternatives)] if alternatives and state["tries"] >= first_switch else None
    explanation = state["shown"]["text"] if passed else help_stage["text"] if help_stage else point["question"]["hint"]
    if not passed:
        turn["source"] = "local"
        turn["hint"] = explanation
        if help_stage:
            turn["guided"]["stage"] = safe_stage(help_stage)
    return {"correct": passed, "explanation": explanation, "turn": turn}
