import json

import pytest
from jsonschema import Draft202012Validator

from backend.app import groq_pool, knowledge, pilot_lessons, premium, premium_tutor
from backend.app.math_engine import Candidate, PAIRS, UNIT_NAMES, render


@pytest.mark.parametrize("course", ["N02", "G01", "M01"])
@pytest.mark.parametrize("level", [1, 2, 3])
def test_pilot_examples_and_checks_share_parameters(course, level):
    samples = pilot_lessons.lesson_samples(course, level)
    if course == "M01":
        assert {tuple(UNIT_NAMES[i] for i in sample.values[1:]) for sample, _ in samples} == set(PAIRS[level - 1])
    lesson = pilot_lessons.public_lesson(course, level)
    assert len(lesson["concepts"]) == len(samples)
    assert "answer" not in json.dumps(lesson).replace('"answer_type"', '')
    for item, (_, practice) in zip(lesson["concepts"], samples):
        assessment = render(practice, level, "algorithmic")
        assert item["practice"]["question"] == assessment["question"]
        assert pilot_lessons.check_lesson(course, item["id"], assessment["answer"])["correct"]
        assert not pilot_lessons.check_lesson(course, item["id"], "999999")["correct"]


def test_addition_and_subtraction_draw_the_correct_exchange():
    add, carry = pilot_lessons.arithmetic_trace("add", 27, 15)
    subtract, borrow = pilot_lessons.arithmetic_trace("subtract", 84, 68)
    assert carry and borrow
    assert add[1]["visual"]["values"] == ["27", "15"]
    assert add[1]["visual"]["exchange"]["before"] == 12
    assert add[1]["visual"]["exchange"]["after"] == 2
    assert add[2]["equation"] == "2 + 1 + 1 = 4"
    assert add[-1]["equation"] == "27 + 15 = 42"
    assert subtract[1]["visual"]["values"] == ["84", "68"]
    assert subtract[1]["visual"]["exchange"]["after"] == 14
    assert subtract[2]["equation"] == "7 − 6 = 1"
    assert subtract[-1]["equation"] == "84 − 68 = 16"
    chained, _ = pilot_lessons.arithmetic_trace("subtract", 1000, 1)
    assert [step["equation"] for step in chained[1:-1]] == ["10 − 1 = 9", "9 − 0 = 9", "9 − 0 = 9", "0 − 0 = 0"]


def test_premium_column_trace_and_alternate_checkpoints():
    addition = Candidate(skill="n02_add", kind="add", values=[99, 1], context=0)
    columns = premium_tutor.column_visual(addition)["states"]
    assert [(column["carry_in"], column["carry_out"]) for column in columns] == [(0, 1), (1, 1)]
    assert columns[-1]["result_digits"] == [0, 0]
    subtraction = Candidate(skill="n02_sub", kind="subtract", values=[502, 187], context=0)
    states = premium_tutor.column_visual(subtraction)["states"]
    assert [move["after"] for move in states[0]["transfers"]] == [[2, 10, 4], [12, 9, 4]]
    assert states[-1]["result_digits"] == [5, 1, 3]
    for candidate, level, method in [
        (Candidate(skill="n02_add", kind="add", values=[27, 15], context=0), 1, "n02_add.jumps"),
        (pilot_lessons.length(5, "km", "m"), 1, "m01_convert.factor"),
    ]:
        key = premium.matching_card(candidate, level)
        methods = {entry["id"]: entry for entry in premium.sheet_for(candidate, level)["methods"]}
        state = premium_tutor.checkpoints(key, candidate, level, method, methods, "local")
        first = state["points"][0]["question"]
        assert "answer" not in premium_tutor.guided_view(state)["question"]
        result = premium_tutor.answer(state, first["exercise_id"], first["answer"])
        assert result["correct"] and result["turn"]["guided"]["step"] == 2


def test_conversion_and_knowledge_are_scoped_to_the_operation():
    stages = pilot_lessons.conversion_trace(5, "km", "m")
    assert [s["visual"]["to"] for s in stages] == ["hm", "dam", "m"]
    assert stages[-1]["verification"] == "5 km = 5000 m"
    assert pilot_lessons.conversion_trace(9, "dm", "cm")[-1]["verification"] == "9 dm = 90 cm"
    excerpt = knowledge.retrieve(pilot_lessons.length(5, "km", "m").model_dump(), 1, "fr")
    assert excerpt["variant"] == "unit_convert_km_m"
    assert set(excerpt["methods"]) == {"m01_convert.ladder", "m01_convert.segments", "m01_convert.factor"}
    assert "5000" not in str(excerpt)
    schema = Draft202012Validator(groq_pool.candidate_schema("m01_convert", 2))
    valid = {"skill": "m01_convert", "kind": "convert", "context": 0, "pair": "m → hm", "quantity": 600}
    assert schema.is_valid(valid)
    assert not schema.is_valid(valid | {"pair": "hm → m"})
    assert render(groq_pool.parse_candidate(valid), 2, "algorithmic")["answer"] == "6"


def test_provider_diagnostic_uses_an_allowlisted_category():
    class Error:
        body = {"error": {"code": "json_validate_failed", "failed_generation": "never store response content"}}

    assert groq_pool.request_failure(Error(), "400") == "provider_400_json_validation"
