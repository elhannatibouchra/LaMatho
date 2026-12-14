"""Build assessment choices from the same quantities as the question."""
from decimal import Decimal
from fractions import Fraction
import random

from .content import tr
from .math_engine import UNITS, UNIT_NAMES, answer_value, correct, validate_choices


def numeric_options(exercise):
    kind = exercise["answer_type"]
    answer = answer_value(kind, exercise["answer"])
    interaction = exercise.get("interaction") or {}
    if interaction.get("kind") == "choose_numbers":
        values = [answer_value(kind, value) for value in interaction["values"]]
        if len(set(values)) != len(values) or values.count(answer) != 1:
            raise ValueError("comparison choices outside operands")
        return values
    candidate = exercise.get("candidate") or {}
    operation = candidate.get("kind")
    params = candidate.get("values") or []
    options = [answer]
    if kind == "fraction":
        a, b, c, d = params
        sign = -1 if operation == "fraction_subtract" else 1
        options += [Fraction(abs(a + sign * c), b + d), Fraction(a, b), Fraction(c, d)]
        step = Fraction(1, answer.denominator)
    elif kind == "decimal":
        a, b = (Decimal(value).scaleb(-2) for value in params)
        options += [abs(a - b) if operation == "decimal_add" else a + b, abs(answer - Decimal("0.01"))]
        step = Decimal("0.01")
    else:
        step = 1
        if operation in {"add", "subtract", "multiply", "divide_exact", "division_remainder"}:
            a, b = params[:2]
            quotient, remainder = divmod(a, b) if b else (0, 0)
            options += {
                "add": [abs(a - b), a], "subtract": [a + b, max(0, a - b + 10)],
                "multiply": [a + b, a * (b - 1)], "divide_exact": [remainder, quotient + 1],
                "division_remainder": [quotient, remainder, max(0, remainder - 1)],
            }[operation]
        elif operation == "convert":
            amount, source, target = params
            options += [amount, amount * UNITS[UNIT_NAMES[target]] // UNITS[UNIT_NAMES[source]]]
        elif operation == "perimeter":
            side = params[0]
            options += [side * 2, side * side]
        elif operation in {"place", "decompose"}:
            number, place = params
            digit = number // place % 10
            options += [digit, digit * place * 10, digit * place // 10]
    options += [abs(answer - step), answer + step, answer + 2 * step]
    limit = 2 if kind == "fraction" else 999999
    return list(dict.fromkeys(value for value in options if 0 <= value <= limit))[:3]


def for_diagnosis(exercise, seed):
    if exercise["choices"]:
        choices = list(exercise["choices"])
        expected = exercise["answer"]
    else:
        values = numeric_options(exercise)
        choices = [{"id": f"value{i}", "label": tr(str(value), str(value), str(value))}
                   for i, value in enumerate(values)]
        matches = [choice for choice in choices if correct(exercise, choice["label"]["fr"])]
        if len(matches) != 1:
            raise ValueError("invalid numerical distractors")
        expected = matches[0]["id"]
    validate_choices(choices, expected)
    random.Random(seed).shuffle(choices)
    return choices, expected
