import pytest

from backend.app.coach_diagnosis import infer


@pytest.mark.parametrize(("kind", "values", "answer", "answer_type", "attempt", "pattern"), [
    ("add", [27, 15], "42", "integer", 32, "carry"),
    ("add", [23, 15], "38", "integer", 28, None),
    ("multiply", [6, 4], "24", "integer", 10, "add_instead"),
    ("convert", [2, 3, 1], "200", "integer", 20, "unit_factor"),
    ("perimeter", [6], "24", "integer", 36, "perimeter"),
    ("perimeter", [4], "16", "integer", 16, None),
    ("fraction_add", [1, 3, 1, 3], "2/3", "fraction", "3/2", "inverse_fraction"),
])
def test_patterns_are_tentative_and_only_reported_for_wrong_answers(kind, values, answer, answer_type, attempt, pattern):
    exercise = {"candidate": {"kind": kind, "values": values}, "answer": answer, "answer_type": answer_type}
    assert infer(exercise, attempt) == pattern
