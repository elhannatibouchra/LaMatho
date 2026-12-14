"""Atomic server-side import and public adapter for the Premium pilots."""
from functools import lru_cache
from hashlib import sha256
import json

from jsonschema import Draft202012Validator

from .content import EXTENDED_COURSES, SOURCE, tr
from . import extended_math
from .math_engine import Candidate, UNIT_NAMES, correct, render
from .premium_numeria import multiplication_steps

ROOT = SOURCE / "premium" / "v1"
VERSION = "premium-1"
COURSE_IDS = frozenset(("N01", "N02", "N03", "N04", "N05", "G01", "M01")) | EXTENDED_COURSES
SKILL_COURSE = {
    "n01_read": "N01", "n01_place": "N01", "n01_compose": "N01", "n01_compare": "N01",
    "n02_add": "N02", "n02_sub": "N02", "n03_multiply": "N03", "n03_divide": "N03",
    "n04_compare": "N04", "n04_calculate": "N04", "n05_compare": "N05", "n05_calculate": "N05", "g01_properties": "G01",
    "g01_perimeter": "G01", "m01_convert": "M01",
    **extended_math.COURSES,
}
CONCEPT_ID = r"^[1-3]\.[0-9]{1,4}$"
VISUALS = {"integer_columns", "decimal_columns", "turn_square", "polygon_lengths", "unit_ladder",
           "place_digits", "number_cards", "number_line", "group_calculation", "array_grid",
           "area_grid", "fraction_pair", "hundred_grid", "shape_compare", "circle_disk", "solid_model", "clock_line"}
ACTIONS = {"reveal_column", "inspect_shape", "trace_sides", "move_unit", "sort_cards", "build_groups", "partition_equal"}
ACTIONS |= {"mark_radius", "advance_clock", "fill_grid"}
EXPECTED_METHODS = {
    "n01_read": {"place_table", "split_groups", "dictation"}, "n01_place": {"columns", "bundles", "expanded"},
    "n01_compose": {"columns", "sum", "reverse"}, "n01_compare": {"left_digits", "number_line", "pair_sort"},
    "n02_add": {"columns", "bundles", "jumps"}, "n02_sub": {"exchange_columns", "unbundle", "count_up"},
    "n03_multiply": {"groups", "array", "split_product"}, "n03_divide": {"grouping", "sharing", "inverse"},
    "n04_compare": {"equal_strips", "line", "same_denominator"}, "n04_calculate": {"strips", "common_parts", "line_steps"},
    "n05_compare": {"decimal_columns", "hundred_grid", "decimal_line"}, "n05_calculate": {"align", "hundredths", "money"},
    "g01_properties": {"corner", "rotate", "trace"}, "g01_perimeter": {"trace", "pairs", "ribbon"},
    "m01_convert": {"ladder", "segments", "factor"},
    **{skill: set(methods) for skill, methods in extended_math.METHODS.items()},
}


def variant(candidate):
    kind, values = candidate.kind, candidate.values
    if candidate.skill in extended_math.SKILLS:
        return extended_math.variant(candidate)
    if kind in {"read", "place", "compose"}:
        return {"read": "read_integer", "place": "place_value", "compose": "compose_integer"}[kind]
    if kind in {"min", "middle", "max"}:
        return "compare_integer_" + kind
    if kind == "division_remainder":
        return "division_remainder_" + ("quotient" if values[2] == 0 else "remainder")
    if kind == "fraction_add" and values[0] * values[3] + values[2] * values[1] > values[1] * values[3]:
        return "fraction_add_over_one"
    if kind == "add":
        a, b = values
        carry = 0
        while a or b:
            carry = (a % 10 + b % 10 + carry) // 10
            if carry:
                return "add_carry"
            a, b = a // 10, b // 10
        return "add_plain"
    if kind == "subtract":
        a, b = values
        while a or b:
            if a % 10 < b % 10:
                return "subtract_exchange"
            a, b = a // 10, b // 10
        return "subtract_plain"
    if kind == "convert":
        _, origin, target = values
        return f"unit_convert_{UNIT_NAMES[origin]}_{UNIT_NAMES[target]}"
    if kind in {"identify", "perimeter"}:
        return kind + "_square"
    if candidate.skill == "g01_properties":
        return "shape_property_square_" + ("right_angles" if kind == "angles" else kind)
    return kind


def stable_exercise(candidate, level, source="algorithmic"):
    item = render(candidate, level, source, reference=True)
    if item["visuals"]:
        mapping = {key: value["shape"] for key, value in item["visuals"].items()}
        item["answer"] = mapping[item["answer"]]
        item["visuals"] = {mapping[key]: value for key, value in item["visuals"].items()}
        item["choices"] = [{**choice, "id": mapping[choice["id"]]} for choice in item["choices"]]
    return item


def validate_check(item, expected):
    if expected in {"<", "=", ">"}:
        expected = {"<": "lt", "=": "eq", ">": "gt"}[expected]
    if not correct(item, expected):
        raise ValueError("Premium reference answer differs from the math engine")


@lru_cache(maxsize=1)
def load():
    manifest = json.loads((ROOT / "manifest.json").read_text(encoding="utf-8"))
    if manifest["version"] != VERSION or set(manifest["courses"]) != COURSE_IDS:
        raise ValueError("Unknown Premium import version")
    files = {}
    for path, digest in manifest["sha256"].items():
        target = (ROOT / path).resolve()
        if not target.is_relative_to(ROOT.resolve()):
            raise ValueError("Invalid Premium path")
        data = target.read_bytes()
        if sha256(data).hexdigest() != digest:
            raise ValueError("Premium import integrity mismatch: " + path)
        files[path] = json.loads(data) if path.endswith(".json") else data.decode("utf-8")
    lesson_schema = Draft202012Validator(files["formats/lesson-premium.schema.json"])
    knowledge_schema = Draft202012Validator(files["formats/knowledge-premium.schema.json"])
    checks = {(row["course_id"], row["concept_id"]): row for row in files["checks.json"]}
    if len(checks) != len(files["checks.json"]):
        raise ValueError("Duplicate Premium check")
    lessons, cards, coverage = {}, {}, {}
    for course in sorted(COURSE_IDS):
        for level in (1, 2, 3):
            lesson = files[f"lessons/{course}/level-{level}.json"]
            lesson_schema.validate(lesson)
            if (lesson["course_id"], lesson["level"]) != (course, level) or len(lesson["concepts"]) > 10000:
                raise ValueError("Invalid Premium lesson key")
            lessons[course, level] = lesson
            for concept in lesson["concepts"]:
                key = (course, concept["id"])
                row = checks[key]
                if key in cards or int(concept["id"].split(".")[0]) != level or row["level"] != level:
                    raise ValueError("Invalid Premium card key")
                exercise, practice = (Candidate.model_validate(row[name]) for name in ("example_candidate", "practice_candidate"))
                if {exercise.skill, practice.skill} != {concept["skill_id"]} or SKILL_COURSE.get(exercise.skill) != course:
                    raise ValueError("Premium skill mismatch")
                if {variant(exercise), variant(practice)} != {concept["variant"]}:
                    raise ValueError("Premium variant mismatch")
                validate_check(stable_exercise(exercise, level), row["example_answer"])
                validate_check(stable_exercise(practice, level), row["practice_answer"])
                for stage in concept["stages"]:
                    if stage["visual"]["kind"] not in VISUALS or (stage.get("action") or {}).get("kind") not in ACTIONS | {None}:
                        raise ValueError("Unknown Premium presentation")
                cards[key] = concept, exercise, practice
    if set(cards) != set(checks):
        raise ValueError("Unlinked Premium checks")
    for row in files["coverage.json"]:
        course, level, skill, semantic = (row[name] for name in ("course_id", "level", "skill_id", "variant"))
        key = (course, level, skill, semantic)
        if key in coverage or not row["concept_ids"]:
            raise ValueError("Duplicate or empty Premium coverage")
        for card_id in row["concept_ids"]:
            concept, example, _ = cards[course, card_id]
            if (int(card_id.split(".")[0]), example.skill, variant(example)) != (level, skill, semantic):
                raise ValueError("Premium coverage mismatch")
        coverage[key] = tuple(row["concept_ids"])
    if set(coverage) != {
        (course, int(card_id.split(".")[0]), example.skill, variant(example))
        for (course, card_id), (_, example, _) in cards.items()
    }:
        raise ValueError("Incomplete Premium coverage")
    knowledge, plans = {}, {}
    for row in files["index.json"]:
        course, skill = row["course_id"], row["skill_id"]
        sheet = files[row["file"]]
        knowledge_schema.validate(sheet)
        if (course, skill) != (sheet["course_id"], sheet["skill_id"]) or SKILL_COURSE.get(skill) != course:
            raise ValueError("Invalid Premium knowledge key")
        methods = {entry["id"] for entry in sheet["methods"]}
        if methods != {f"{skill}.{method}" for method in EXPECTED_METHODS[skill]}:
            raise ValueError("Unregistered Premium method")
        if set(sheet["operations"]) != {c.kind for _, c, _ in cards.values() if c.skill == skill}:
            raise ValueError("Premium knowledge operation mismatch")
        knowledge[course, skill] = sheet
        for plan in sheet["guided_plans"]:
            card_id = plan["concept_id"]
            card, example, practice = cards[course, card_id]
            if (example.skill, example.kind, card["variant"]) != (skill, plan["operation"], plan["variant"]):
                raise ValueError("Premium guided plan mismatch")
            if plan["example"] != checks[course, card_id]["example"] or plan["method_id"] not in methods:
                raise ValueError("Premium guided plan reference mismatch")
            validate_check(stable_exercise(practice, plan["level"]), plan["practice_checkpoint"]["expected"])
            plans[course, card_id] = plan
    if set(knowledge) != {(course, skill) for skill, course in SKILL_COURSE.items()}:
        raise ValueError("Incomplete Premium knowledge index")
    return lessons, cards, coverage, knowledge, plans, files["formats/agent_policy.md"]


def card(course, key):
    return load()[1].get((course, key))


def covered(candidate, level):
    course = SKILL_COURSE.get(candidate.skill)
    if not course:
        return True
    try:
        return (course, level, candidate.skill, variant(candidate)) in load()[2]
    except (IndexError, ValueError):
        return False


def targets(course, level, slots):
    """The preparations required by the actual assessment slots."""
    kinds = {(skill, kind) for skill, operations in slots for kind in operations}
    return {key for (cid, key), (_, example, _) in load()[1].items()
            if cid == course and key.startswith(f"{level}.") and (example.skill, example.kind) in kinds}


def matching_card(candidate, level):
    course = SKILL_COURSE.get(candidate.skill)
    ids = load()[2].get((course, level, candidate.skill, variant(candidate)), ())
    return (course, ids[0]) if ids else None


def stage_view(stage):
    return {**stage, "visual": {key: value for key, value in stage["visual"].items() if key != "spec"}}


def teach_stages(concept, candidate):
    stages = [stage_view(stage) for stage in concept["stages"]]
    if candidate.skill in extended_math.SKILLS:
        if candidate.kind == 'unit_convert':
            _, _, answer, _, factor, _ = extended_math.conversion(candidate.skill, candidate.values)
            for index, stage in enumerate(stages):
                stage['visual'].update(value_before=candidate.values[0], factor=factor)
                if index:
                    stage['visual']['value_after'] = answer
        if candidate.kind in {'unit_convert', 'subtract', 'area_square', 'area_rectangle'}:
            stages[-1]['visual']['settled'] = True
        return stages
    if candidate.kind == "multiply" and candidate.skill not in extended_math.SKILLS:
        a, b = candidate.values
        stages.insert(-1, {"text": tr(
            "En calcul posé, multiplie d’abord avec les unités du nombre du bas, de droite à gauche. S’il a des dizaines, utilise une nouvelle ligne et décale-la d’une place. Puis additionne les lignes.",
            "In column multiplication, start with the bottom ones digit and work from right to left. If there are tens, use a new row shifted one place. Then add the rows.",
            "في الضرب العمودي، ابدأ بآحاد العدد السفلي واحسب من اليمين إلى اليسار. إذا وُجدت عشرات فاستعمل سطرًا جديدًا وأزحه منزلة واحدة. ثم اجمع السطور."),
            "visual": multiplication_steps(a, b), "action": {"kind": "multiply_columns"},
            "equation": f"{a} × {b} = {a * b}"})
    return stages


def public_practice(item):
    return {key: item[key] for key in ("question", "answer_type", "choices", "visuals", "interaction")}


def recap(concept, item):
    if item['skill_id'] not in extended_math.SKILLS and item["candidate"]["kind"] in {"add", "subtract", "decimal_add", "decimal_subtract"}:
        return item["explanation"]
    return concept["recap"]


PLAIN_INTRODUCTIONS = {
    "add_plain": tr("Additionner, c’est réunir deux quantités. Place les unités sous les unités et les dizaines sous les dizaines. Dans cet exemple, chaque colonne donne un seul chiffre.",
                    "Addition joins two amounts. Place ones under ones and tens under tens. In this example, each column gives a single digit.",
                    "الجمع هو ضم كميتين. ضع الآحاد تحت الآحاد والعشرات تحت العشرات. في هذا المثال نحصل على رقم واحد في كل منزلة."),
    "subtract_plain": tr("Soustraire, c’est retirer une quantité pour savoir ce qu’il reste. Aligne les chiffres de même valeur. Ici, on a assez dans chaque colonne pour retirer directement.",
                         "Subtraction takes away an amount to find what is left. Align digits with the same place value. Here, each column has enough to subtract directly.",
                         "الطرح هو إزالة كمية لمعرفة ما تبقّى. حاذِ الأرقام في المنزلة نفسها. هنا يمكن أن تطرح مباشرة في كل منزلة."),
}


def public_lesson(course, level):
    lesson = load()[0][course, level]
    concepts = []
    for concept in lesson["concepts"]:
        _, example, practice = card(course, concept["id"])
        assessment = stable_exercise(practice, level)
        number = example.values[0] if example.kind == "read" else None
        qualifier = (tr(f"{len(str(number))} chiffres", f"{len(str(number))} digits", f"{len(str(number))} أرقام")
                     if number is not None else None)
        concepts.append({
            **{key: concept[key] for key in ("id", "title", "problem", "learning_outcome")},
            "introduction": PLAIN_INTRODUCTIONS.get(concept["variant"], concept["introduction"]),
            **({"label": concept["label"]} if "label" in concept else {}),
            **({"qualifier": qualifier} if qualifier else {}),
            "stages": teach_stages(concept, example),
            "practice": public_practice(assessment),
            "recall": concept["practice"].get("review_mode") == "finite_fact_recall",
        })
    return {"level": level, "concepts": concepts, "units": lesson["units"], "format": VERSION}


def check_lesson(course, key, response):
    selected = card(course, key)
    if not selected:
        return None
    concept, _, practice = selected
    item = stable_exercise(practice, int(key.split(".")[0]))
    success = correct(item, response)
    return {"correct": success, "feedback": item["explanation"] if success else item["hint"],
            "recap": recap(concept, item) if success else None}


def sheet_for(candidate, level):
    if not covered(candidate, level):
        return None
    return load()[3].get((SKILL_COURSE.get(candidate.skill), candidate.skill))
