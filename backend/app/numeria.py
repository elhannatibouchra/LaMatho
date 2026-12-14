"""Exact Numeria operations for parameterized exercises and tutoring."""
from decimal import Decimal
from fractions import Fraction
from math import lcm
from operator import add, mul, sub
import random

from .content import NUMERIA, tr

SKILLS = {skill: tuple(spec["operations"]) for course in NUMERIA.values()
          for skill, spec in course["generation"].items()}
DOMAINS = {skill: spec["level_domains"] for course in NUMERIA.values()
           for skill, spec in course["generation"].items()}
RULES = {
    "add": "[a, b], at least one nonzero", "subtract": "[a, b], a >= b",
    "multiply": "[number of groups, size of each group]",
    "divide_exact": "[dividend, divisor], zero remainder",
    "division_remainder": "[dividend, divisor, part], part 0 = quotient, part 1 = remainder",
    "compare_fraction": "[numerator A, denominator A, numerator B, denominator B]",
    "fraction_add": "[numerator A, denominator A, numerator B, denominator B]",
    "fraction_subtract": "[numerator A, denominator A, numerator B, denominator B], A >= B",
    "compare_decimal": "[A in hundredths, B in hundredths]",
    "decimal_add": "[A in hundredths, B in hundredths]",
    "decimal_subtract": "[A in hundredths, B in hundredths], A >= B",
}
FRACTIONS = {"compare_fraction", "fraction_add", "fraction_subtract"}
DECIMALS = {"compare_decimal", "decimal_add", "decimal_subtract"}
COMPARISONS = {"compare_fraction", "compare_decimal"}
DIVISION = {"divide_exact", "division_remainder"}
SIGNS = {"lt": "<", "eq": "=", "gt": ">"}
OPERATORS = {"add": ("+", add), "subtract": ("−", sub), "multiply": ("×", mul),
             "fraction_add": ("+", add), "fraction_subtract": ("−", sub),
             "decimal_add": ("+", add), "decimal_subtract": ("−", sub)}


def limits(kind, level):
    index = level - 1
    if kind in {"add", "subtract"}:
        cap = (99, 999, 9999)[index]
        return (0, cap), (0, cap)
    if kind == "multiply":
        return (2, (10, 30, 50)[index]), (2, (10, 10, 20)[index])
    if kind in DIVISION:
        divisor = (10, 12, 20)[index]
        return (2, divisor * ((10, 20, 50)[index] + 1) - 1), (2, divisor)
    cap = (990, 9999, 99999)[index]
    return (0, cap), (0, cap)


def compatible(a, b, level):
    if level == 1:
        return a == b and a <= 10
    if level == 2:
        return max(a, b) % min(a, b) == 0
    return lcm(a, b) <= 60


def operands(kind, values, level):
    if len(values) != (4 if kind in FRACTIONS else 3 if kind == "division_remainder" else 2):
        raise ValueError("wrong number of parameters")
    if kind in FRACTIONS:
        n, a, m, b = values
        if not (0 < n < a <= 12 and 0 < m < b <= 12 and compatible(a, b, level)):
            raise ValueError("incompatible fractions for level")
        left, right = Fraction(n, a), Fraction(m, b)
    else:
        left, right = values[:2]
        if not all(low <= value <= high for value, (low, high) in zip(values, limits(kind, level))):
            raise ValueError("out of range")
        if kind in DIVISION:
            quotient, remainder = divmod(left, right)
            if not 1 <= quotient <= (10, 20, 50)[level - 1]:
                raise ValueError("quotient outside level")
            if (kind == "divide_exact" and remainder) or (kind == "division_remainder" and values[2] not in (0, 1)):
                raise ValueError("invalid division parameters")
        if kind in DECIMALS:
            if level == 1 and (left % 10 or right % 10):
                raise ValueError("expected tenths at level 1")
            left, right = Decimal(left).scaleb(-2), Decimal(right).scaleb(-2)
    if kind.endswith("subtract") and left < right:
        raise ValueError("negative subtraction")
    if kind == "add" and left == right == 0:
        raise ValueError("empty sum")
    return left, right


def local_values(kind, level, rng=random):
    if kind in FRACTIONS:
        limit = 10 if level == 1 else 12
        a = rng.randint(2, limit)
        b = rng.choice([d for d in range(2, limit + 1) if compatible(a, d, level)])
        n, m = rng.randrange(1, a), rng.randrange(1, b)
        if kind == "fraction_subtract" and n * b < m * a:
            n, a, m, b = m, b, n, a
        return [n, a, m, b]
    left, right = (rng.randint(low, high) for low, high in limits(kind, level))
    if kind in DIVISION:
        quotient = rng.randint(1, (10, 20, 50)[level - 1])
        if kind == "divide_exact":
            return [quotient * right, right]
        return [quotient * right + rng.randrange(right), right, rng.randrange(2)]
    if kind in DECIMALS and level == 1:
        left, right = left // 10 * 10, right // 10 * 10
    if kind.endswith("subtract") and right > left:
        left, right = right, left
    if kind == "add" and left == right == 0:
        right = 1
    return [left, right]


def hash_values(kind, values):
    if kind in FRACTIONS:
        values = [str(Fraction(*values[:2])), str(Fraction(*values[2:]))]
    return sorted(values) if kind in COMPARISONS | {"add", "multiply", "fraction_add", "decimal_add"} else values


def decimal_text(value):
    text = format(value, "f")
    return text.rstrip("0").rstrip(".") if "." in text else text


def expressions(kind, values, left, right, level, context):
    if kind in FRACTIONS:
        return [f"{values[0]}/{values[1]}", f"{values[2]}/{values[3]}"]
    if kind in DECIMALS:
        places = 1 if level == 1 else 2
        return [format(left, f".{places}f"), format(right, ".2f" if context % 2 else f".{places}f")]
    return [str(left), str(right)]


def lesson_hint(kind):
    if kind in FRACTIONS:
        return tr("Compare des parts de la même taille. Cherche un dénominateur commun.", "Compare equal-sized parts. Find a common denominator.", "قارن أجزاء لها الحجم نفسه. ابحث عن مقام مشترك.")
    if kind in DECIMALS:
        return tr("Aligne les unités, les dixièmes et les centièmes.", "Align the ones, tenths and hundredths.", "حاذ منازل الآحاد والأعشار والأجزاء من مئة.")
    if kind in DIVISION | {"multiply"}:
        return tr("Dessine des groupes égaux et vérifie combien il reste.", "Draw equal groups and check how many are left.", "ارسم مجموعات متساوية وتحقق مما تبقّى.")
    return tr("Aligne les chiffres par colonne et commence par les unités.", "Line up the digits by place and start with the ones.", "حاذ الأرقام حسب منازلها وابدأ بالآحاد.")


def render(kind, values, level, context):
    left, right = operands(kind, values, level)
    a, b = expressions(kind, values, left, right, level, context)
    hint = lesson_hint(kind)
    choices = []
    if kind in COMPARISONS:
        answer = "lt" if left < right else "gt" if left > right else "eq"
        choices = [{"id": key, "label": tr(sign, sign, sign)} for key, sign in SIGNS.items()]
        random.shuffle(choices)
        question = tr(f"Compare {a} et {b}. Choisis le signe.", f"Compare {a} and {b}. Choose the sign.", f"قارن {a} و{b}. اختر الرمز.")
        if kind in FRACTIONS:
            denominator = lcm(values[1], values[3])
            evidence = f"{int(left * denominator)}/{denominator} {SIGNS[answer]} {int(right * denominator)}/{denominator}"
        else:
            evidence = f"{left:.2f} {SIGNS[answer]} {right:.2f}"
        explanation = tr(evidence, evidence, evidence)
    elif kind in DIVISION:
        quotient, remainder = divmod(left, right)
        asks_remainder = kind == "division_remainder" and values[2] == 1
        answer = str(remainder if asks_remainder else quotient)
        if kind == "divide_exact":
            question = tr(f"Calcule {a} ÷ {b}.", f"Work out {a} ÷ {b}.", f"احسب {a} ÷ {b}.")
        elif asks_remainder:
            question = tr(f"Quel est le reste de {a} ÷ {b} ?", f"What is the remainder of {a} ÷ {b}?", f"ما باقي قسمة {a} على {b}؟")
        else:
            question = tr(f"Quel est le quotient entier de {a} ÷ {b} ?", f"What is the whole-number quotient of {a} ÷ {b}?", f"ما خارج القسمة الصحيحة لـ {a} على {b}؟")
        evidence = f"{a} = {b} × {quotient} + {remainder}"
        explanation = tr(evidence, evidence, evidence)
    else:
        sign, operation = OPERATORS[kind]
        calculated = operation(left, right)
        answer = decimal_text(calculated) if kind in DECIMALS else str(calculated)
        expression = f"{a} {sign} {b}"
        question = tr(f"Calcule {expression}.", f"Work out {expression}.", f"احسب {expression}.")
        if kind in FRACTIONS:
            denominator = lcm(values[1], values[3])
            evidence = f"{int(left * denominator)}/{denominator} {sign} {int(right * denominator)}/{denominator} = {answer}"
        elif kind in DECIMALS:
            evidence = f"{left:.2f} {sign} {right:.2f} = {answer}"
        else:
            evidence = f"{expression} = {answer}"
        explanation = tr(evidence, evidence, evidence)
    answer_type = "choice" if choices else "fraction" if kind in FRACTIONS else "decimal" if kind in DECIMALS else "integer"
    visual = ("fraction_pair" if kind in FRACTIONS else "decimal_columns" if kind in DECIMALS
              else "group_calculation" if kind in DIVISION | {"multiply"} else "integer_columns")
    return {"question": question, "hint": hint, "answer": answer, "answer_type": answer_type,
            "choices": choices, "explanation": explanation,
            "interaction": {"kind": visual, "values": [a, b], "operation": kind}}
