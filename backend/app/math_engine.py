"""Validated exercise parameters and server-owned trilingual rendering."""
from hashlib import sha256
from decimal import Decimal
from fractions import Fraction
import json
import random
import re
from typing import Literal
import unicodedata
from uuid import uuid4

from pydantic import BaseModel, ConfigDict, Field

from .content import SOURCE, tr
from . import extended_math, numeria
from .number_words import spell_integer

VERSION = "1.2"
FIGURES = json.loads((SOURCE / "geometry.json").read_text(encoding="utf-8"))
LOCALES = ("fr", "en", "ar")
PLACES = (1, 10, 100, 1000, 10000, 100000)
# Keep the first five indexes stable for saved exercises and tutor plans.
UNITS = {"mm": 1, "cm": 10, "dm": 100, "m": 1000, "km": 1000000, "dam": 10000, "hm": 100000}
UNIT_NAMES = tuple(UNITS)
UNIT_LADDER = tuple(sorted(UNITS, key=UNITS.get, reverse=True))
PAIRS = (
    (("cm", "mm"), ("dm", "cm"), ("m", "dm"), ("m", "cm"), ("km", "m")),
    (("cm", "m"), ("mm", "cm"), ("dm", "m"), ("m", "km"), ("m", "mm"), ("dam", "m"), ("m", "hm")),
    (("cm", "m"), ("mm", "dm"), ("km", "cm"), ("mm", "m"), ("dm", "cm"), ("hm", "cm"), ("km", "dam")),
)
CONTEXT = (
    tr("Au marché", "At the market", "في السوق"),
    tr("Dans le jardin", "In the garden", "في الحديقة"),
    tr("À l’atelier", "In the workshop", "في الورشة"),
    tr("Près du pont", "By the bridge", "قرب الجسر"),
    tr("Dans la cour", "In the courtyard", "في الساحة"),
    tr("Devant le palais", "By the palace", "أمام القصر"),
)
BONUS_CONTEXT = {
    "n": (
        tr("Sur la serrure", "On the lock", "على القفل"),
        tr("Devant la porte", "At the gate", "أمام البوابة"),
        tr("Sur le cadran", "On the dial", "على القرص"),
        tr("Au passage secret", "At the secret passage", "عند الممر السري"),
        tr("Sur le panneau de la porte", "On the gate panel", "على لوحة البوابة"),
        tr("Près des gonds", "By the hinges", "قرب المفصلات"),
    ),
    "g": (
        tr("Devant la place royale", "At the royal plaza", "أمام الساحة الملكية"),
        tr("Sur le plan de la place", "On the plaza map", "على خريطة الساحة"),
        tr("Près du dallage", "By the paving stones", "قرب البلاط"),
        tr("À côté du kiosque", "Next to the pavilion", "بجوار الجناح"),
        tr("Dans la cour royale", "In the royal courtyard", "في الفناء الملكي"),
        tr("À la bordure de la place", "At the edge of the plaza", "عند حافة الساحة"),
    ),
    "m": (
        tr("À l’entrée du pont", "At the bridge entrance", "عند مدخل الجسر"),
        tr("Du côté du château", "On the castle side", "من جهة القلعة"),
        tr("Au milieu du pont", "At the centre of the bridge", "في وسط الجسر"),
        tr("Au pied du garde-corps", "Beside the railing", "بجوار الدرابزين"),
        tr("Près du pont-levis", "By the drawbridge", "بالقرب من الجسر المتحرك"),
        tr("Sur l’autre rive", "On the other bank", "على الضفة الأخرى"),
    ),
}
SKILLS = {
    "n01_read": ("read",), "n01_place": ("place", "decompose"),
    "n01_compose": ("compose",), "n01_compare": ("min", "max", "middle"),
    "g01_properties": ("sides", "angles", "vertices", "identify", "equal"),
    "g01_perimeter": ("perimeter",), "m01_convert": ("convert",),
    **numeria.SKILLS,
    **extended_math.SKILLS,
}


def lesson_variants(skill, index, level):
    if skill == "n01_compare":
        return ("middle",) if index % 2 else ("min", "max")
    if skill == "n01_place":
        return ("decompose",) if level > 1 else ("place",)
    if skill == "g01_properties":
        return ("identify",) if index == 0 else tuple(kind for kind in SKILLS[skill] if kind != "identify")
    return SKILLS[skill]


def lesson_slots(plan, level):
    counts = {}
    for skill in plan:
        if isinstance(skill, tuple):
            yield skill
            continue
        index = counts.get(skill, 0)
        yield skill, lesson_variants(skill, index, level)
        counts[skill] = index + 1

RULES = {
    "read": "[number]", "place": "[number, place power of 10]",
    "decompose": "[number, place power of 10] with a nonzero digit in that place",
    "compose": "[number with at least two nonzero digits]",
    "min": "[two distinct numbers]", "max": "[two distinct numbers]",
    "middle": "[three distinct numbers]", "sides": "[]", "angles": "[]", "vertices": "[]",
    "identify": "[]", "equal": "[]", "perimeter": "[side in cm]",
    "convert": "[quantity, from unit index, to unit index]; " + ", ".join(f"{i}:{unit}" for i, unit in enumerate(UNIT_NAMES)),
    **numeria.RULES,
    **{key: value for key, value in extended_math.RULES.items() if key not in numeria.RULES},
}
PROPERTY = {
    "sides": tr("Combien de côtés a le carré ?", "How many sides does a square have ?", "كم ضلعا للمربع؟"),
    "angles": tr("Combien d’angles droits a le carré ?", "How many right angles does a square have?", "كم زاوية قائمة للمربع؟"),
    "vertices": tr("Combien de sommets a le carré ?", "How many vertices does a square have?", "كم رأسا للمربع؟"),
    "equal": tr("Combien de côtés du carré ont la même longueur ?", "How many sides of the square have the same length?", "كم ضلعا متساوي الطول في المربع؟"),
}
COMPARE = {
    "min": tr("Quel nombre est le plus petit parmi {list} ?", "Which is the smallest number in {list}?", "ما أصغر عدد بين {list}؟"),
    "max": tr("Quel nombre est le plus grand parmi {list} ?", "Which is the greatest number in {list}?", "ما أكبر عدد بين {list}؟"),
    "middle": tr("Quel nombre se place au milieu après avoir rangé {list} ?", "Which number is in the middle after sorting {list}?", "ما العدد الذي يقع في الوسط بعد ترتيب {list}؟"),
}


class Candidate(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)

    skill: Literal[tuple(SKILLS)]
    kind: Literal[tuple(RULES)]
    values: list[int] = Field(max_length=4)
    context: int = Field(ge=0, lt=len(CONTEXT))


def ascii_digits(value):
    return "".join(str(unicodedata.decimal(ch)) if ch.isdecimal() else ch for ch in value)


def normalize_response(value):
    return ascii_digits(value).replace("٫", ".").replace("⁄", "/").replace("−", "-").strip()


def bounded(value, low, high):
    if not low <= value <= high:
        raise ValueError("out of range")


def number_limits(level):
    return ((0, 999), (1000, 99999), (100000, 999999))[level - 1]


def side_limits(level):
    return ((2, 12), (13, 40), (41, 250))[level - 1]


def converted(values, level):
    quantity, from_index, to_index = values
    bounded(from_index, 0, len(UNITS) - 1)
    bounded(to_index, 0, len(UNITS) - 1)
    origin, target = UNIT_NAMES[from_index], UNIT_NAMES[to_index]
    if (origin, target) not in PAIRS[level - 1]:
        raise ValueError("incompatible unit pair")
    bounded(quantity, 1, (999, 99999, 999999)[level - 1])
    result, remainder = divmod(quantity * UNITS[origin], UNITS[target])
    if remainder or not 0 < result <= 999999:
        raise ValueError("expected exact integer conversion")
    return origin, target, result


def validate(candidate, level, skills):
    skill, kind, values = candidate.skill, candidate.kind, candidate.values
    if skill not in skills or kind not in SKILLS[skill]:
        raise ValueError("operation does not match skill")
    if skill in extended_math.SKILLS:
        extended_math.validate(skill, kind, values, level)
        return
    if skill in numeria.SKILLS:
        numeria.operands(kind, values, level)
        return
    expected_length = {"read": 1, "place": 2, "decompose": 2, "compose": 1, "min": 2, "max": 2,
                       "middle": 3, "perimeter": 1, "convert": 3}.get(kind, 0)
    if len(values) != expected_length:
        raise ValueError("wrong number of parameters")
    if skill.startswith("n01"):
        low, high = number_limits(level)
        for value in values[:1] if kind in {"place", "decompose"} else values:
            bounded(value, low, high)
        if kind in {"place", "decompose"}:
            number, place = values
            if place not in PLACES or place > max(1, number) or (kind == "decompose" and number // place % 10 == 0):
                raise ValueError("invalid place")
        if kind == "compose" and sum(digit != "0" for digit in str(values[0])) < 2:
            raise ValueError("empty decomposition")
        if kind in COMPARE and len(set(values)) != len(values):
            raise ValueError("ambiguous comparison")
    elif kind == "perimeter":
        bounded(values[0], *side_limits(level))
    elif kind == "convert":
        converted(values, level)


def hash_candidate(candidate):
    if candidate.skill in extended_math.SKILLS and candidate.kind in {'add', 'area_rectangle'}:
        values = sorted(candidate.values)
    elif candidate.skill in numeria.SKILLS:
        values = numeria.hash_values(candidate.kind, candidate.values)
    else:
        values = sorted(candidate.values) if candidate.kind in COMPARE else candidate.values
    key = [candidate.skill, candidate.kind, values]
    if not values:
        key.append(candidate.context)
    return sha256(json.dumps(key, separators=(",", ":")).encode()).hexdigest()


def parts_of(number):
    return [int(digit) * 10 ** place for place, digit in reversed(list(enumerate(str(number)[::-1]))) if digit != "0"]


def local_candidate(skill, level, kind):
    if skill in extended_math.SKILLS:
        return Candidate(skill=skill, kind=kind, values=extended_math.local_values(skill, kind, level),
                         context=random.randrange(len(CONTEXT)))
    if skill in numeria.SKILLS:
        return Candidate(skill=skill, kind=kind, values=numeria.local_values(kind, level),
                         context=random.randrange(len(CONTEXT)))
    low, high = number_limits(level)
    number = random.randint(low, high)
    if kind in {"place", "decompose"}:
        number = max(number, 1)
        places = [place for place in PLACES if place <= number and (kind == "place" or number // place % 10)]
        values = [number, random.choice(places)]
    elif kind == "compose":
        while len(parts_of(number)) < 2:
            number = random.randint(low, high)
        values = [number]
    elif kind in COMPARE:
        start = max(low, number - (60, 500, 5000)[level - 1])
        end = min(high, number + (60, 500, 5000)[level - 1])
        values = random.sample(range(start, end + 1), 3 if kind == "middle" else 2)
    elif kind == "read":
        values = [number]
    elif kind == "perimeter":
        values = [random.randint(*side_limits(level))]
    elif kind == "convert":
        origin, target = random.choice(PAIRS[level - 1])
        step = max(1, UNITS[target] // UNITS[origin])
        cap = min((9, 18, 65)[level - 1], (999, 99999, 999999)[level - 1] // step,
                  999999 // max(1, UNITS[origin] // UNITS[target]))
        values = [random.randint(1, cap) * step, UNIT_NAMES.index(origin), UNIT_NAMES.index(target)]
    else:
        values = []
    return Candidate(skill=skill, kind=kind, values=values, context=random.randrange(len(CONTEXT)))


def fill(text, **data):
    return {locale: text[locale].format(**{key: val[locale] if isinstance(val, dict) else val for key, val in data.items()})
            for locale in LOCALES}


def is_square(points):
    if len(points) != 4 or len(set(map(tuple, points))) != 4:
        return False
    edges = [(points[(i + 1) % 4][0] - x, points[(i + 1) % 4][1] - y) for i, (x, y) in enumerate(points)]
    return len({x * x + y * y for x, y in edges}) == 1 and all(
        x * edges[(i + 1) % 4][0] + y * edges[(i + 1) % 4][1] == 0
        for i, (x, y) in enumerate(edges)
    )


SHAPE_HINTS = {
    "rectangle": tr("Cette forme a des angles droits. Compare aussi les longueurs de ses côtés.", "This shape has right angles. Compare its side lengths as well.", "لهذا الشكل زوايا قائمة. قارن أيضا أطوال أضلاعه."),
    "rhombus": tr("Les côtés sont égaux. Vérifie aussi les angles avec le coin d’une feuille.", "The sides are equal. Check the angles with the corner of a sheet of paper.", "الأضلاع متساوية. تحقّق أيضا من الزوايا باستعمال ركن ورقة."),
    "triangle": tr("Compte les côtés de la figure que tu as choisie.", "Count the sides of the shape you chose.", "عدّ أضلاع الشكل الذي اخترته."),
}


def render(candidate, level, source, bonus=False, *, reference=False):
    validate(candidate, level, (candidate.skill,))
    kind, values = candidate.kind, candidate.values
    choices, visuals = [], {}
    interaction = None
    traps = {}
    if candidate.skill in extended_math.SKILLS:
        item = extended_math.render(candidate, fill, random)
        if item['choices']:
            if not reference:
                ordered = {choice['id']: chr(97 + index) for index, choice in enumerate(item['choices'])}
                item['answer'] = ordered[item['answer']]
                item['choices'] = [{**choice, 'id': ordered[choice['id']]} for choice in item['choices']]
            validate_choices(item['choices'], item['answer'])
        return {**item, 'exercise_id': uuid4().hex, 'skill_id': candidate.skill, 'level': level,
                'source': source, 'content_hash': hash_candidate(candidate), 'visuals': visuals, 'traps': traps,
                'candidate': candidate.model_dump()}
    if candidate.skill in numeria.SKILLS:
        item = numeria.render(kind, values, level, candidate.context)
        if item["choices"]:
            validate_choices(item["choices"], item["answer"])
        if bonus:
            context = BONUS_CONTEXT["n"][candidate.context]
            item["question"] = {lang: f"{context[lang]} · {question}" for lang, question in item["question"].items()}
        return {**item, "exercise_id": uuid4().hex, "skill_id": candidate.skill, "level": level,
                "source": source, "content_hash": hash_candidate(candidate), "visuals": visuals, "traps": traps,
                "candidate": candidate.model_dump()}
    if kind == "read":
        answer = values[0]
        words = {lang: ascii_digits(spell_integer(answer, lang)) for lang in LOCALES}
        if any(re.search(r"\d", text) for text in words.values()):
            raise ValueError("number words contain numeral")
        question = fill(tr("Écris en chiffres « {words} ».", "Write “{words}” in digits.", "اكتب «{words}» بالأرقام."), words=words)
        hint = tr("Écoute les milliers avant les centaines, les dizaines et les unités.", "Listen for thousands before hundreds, tens and ones.", "انتبه إلى الآلاف ثم المئات والعشرات والآحاد.")
        explanation = fill(tr("« {words} » s’écrit {n}.", "“{words}” is {n}.", "«{words}» يكتب {n}."), words=words, n=answer)
    elif kind in {"place", "decompose"}:
        number, place = values
        digit = number // place % 10
        answer = digit * place
        question = fill(
            tr("Dans {n}, quelle est la valeur du chiffre à la position {p} ?", "In {n}, what is the value of the digit in the {p} place?", "في {n}، ما قيمة الرقم في المنزلة {p}؟"),
            n=number, p=place,
        )
        if kind == "decompose":
            terms = " + ".join("□" if part == answer else str(part) for part in parts_of(number))
            question = fill(tr("Complète la décomposition : {n} = {terms}.", "Complete the expanded form: {n} = {terms}.", "أكمل التفكيك: {n} = {terms}."), n=number, terms=terms)
        hint = tr("En partant des unités, chaque position à gauche vaut 10 fois plus.", "Starting at the ones, each place to the left is worth 10 times as much.", "ابدأ من الآحاد. قيمة كل منزلة إلى اليسار تساوي 10 أضعاف سابقتها.")
        explanation = tr(f"{digit} × {place} = {answer}.", f"{digit} × {place} = {answer}.", f"{digit} × {place} = {answer}.")
        interaction = {"kind": "place_digits", "digits": str(number)}
        traps[str(digit)] = tr("Le chiffre se lit seul. Sa valeur dépend de sa colonne.", "The digit can be read alone. Its value depends on its column.", "يمكن قراءة الرقم بمفرده. تتوقف قيمته على منزلته.")
    elif kind == "compose":
        answer = values[0]
        terms = " + ".join(map(str, parts_of(answer)))
        question = fill(tr("Quel nombre correspond à {terms} ?", "What number is {terms}?", "ما العدد الموافق لـ {terms}؟"), terms=terms)
        hint = tr("Additionne les différentes valeurs de position.", "Add the place values together.", "اجمع القيم المكانية.")
        explanation = tr(f"{terms} = {answer}.", f"{terms} = {answer}.", f"{terms} = {answer}.")
    elif kind in COMPARE:
        ordered = sorted(values)
        answer = ordered[{"min": 0, "max": -1, "middle": 1}[kind]]
        question = fill(COMPARE[kind], list=" / ".join(map(str, values)))
        hint = tr("Compare les chiffres en partant de la gauche lorsque les nombres ont autant de chiffres.", "Compare digits from the left when the numbers have the same number of digits.", "قارن الأرقام من اليسار إذا كان للأعداد العدد نفسه من الأرقام.")
        order = " < ".join(map(str, ordered))
        explanation = fill(tr("Voici l’ordre croissant : {order}.", "Here they are in ascending order: {order}.", "الترتيب التصاعدي هو {order}."), order=order)
        interaction = {"kind": "choose_numbers", "values": [str(value) for value in values]}
    elif kind == "perimeter":
        side = values[0]
        answer = 4 * side
        question = fill(tr("Le côté du carré mesure {n} cm. Quel est son périmètre en cm ?", "The square has side length {n} cm. What is its perimeter in cm?", "طول ضلع المربع {n} cm. ما محيطه بـ cm؟"), n=side)
        hint = tr("Additionne les longueurs des 4 côtés égaux.", "Add the lengths of all 4 equal sides.", "اجمع أطوال الأضلاع الـ 4 المتساوية.")
        explanation = tr(f"4 × {side} = {answer} cm.", f"4 × {side} = {answer} cm.", f"4 × {side} = {answer} cm.")
        interaction = {"kind": "square_side", "side": side}
        traps[str(side)] = tr("Tu as la longueur d’un côté. Pour le tour complet, compte les 4 côtés.", "You have one side. Count all 4 sides to go right around.", "هذا طول ضلع واحد. للمحيط الكامل، احسب الأضلاع الـ 4.")
        traps[str(side * side)] = tr("Le périmètre mesure le tour. Suis les bords avec ton doigt.", "Perimeter measures the way around. Trace the edges with your finger.", "يقيس المحيط طول الحدود. تتبّع الحواف بإصبعك.")
    elif kind == "convert":
        quantity = values[0]
        origin, target, answer = converted(values, level)
        question = fill(tr("Convertis {n} en {to}.", "Convert {n} to {to}.", "حوّل {n} إلى {to}."), n=f"{quantity} {origin}", to=target)
        if UNITS[origin] > UNITS[target]:
            factor, operator = UNITS[origin] // UNITS[target], "×"
            relation = f"1 {origin} = {factor} {target}"
        else:
            factor, operator = UNITS[target] // UNITS[origin], "÷"
            relation = f"1 {target} = {factor} {origin}"
        hint = fill(
            tr("Repère les deux unités. {relation}. Vers une unité plus petite, multiplie par 10 à chaque case. Vers une plus grande, divise.",
               "Find both units. {relation}. For each step to a smaller unit, multiply by 10. For each step to a larger unit, divide.",
               "حدّد الوحدتين. {relation}. اضرب في 10 عند كل انتقال إلى وحدة أصغر، واقسم عند الانتقال إلى وحدة أكبر."),
            relation=relation,
        )
        equation = f"{quantity} {operator} {factor} = {answer} {target}"
        explanation = tr(equation, equation, equation)
        interaction = {"kind": "length_units", "amount": quantity, "from_unit": origin, "to_unit": target}
        traps[str(quantity)] = tr("La longueur reste la même, mais le nombre d’unités change.", "The length stays the same, but the number of units changes.", "يبقى الطول نفسه، لكن عدد الوحدات يتغير.")
        if operator == "÷":
            traps[str(quantity * factor)] = tr("L’unité demandée est plus grande. Il faut regrouper en divisant.", "The requested unit is larger. Group the smaller units by dividing.", "الوحدة المطلوبة أكبر. اجمع الوحدات الأصغر بالقسمة.")
        elif quantity % factor == 0:
            traps[str(quantity // factor)] = tr("L’unité demandée est plus petite. Il en faut davantage pour la même longueur.", "The requested unit is smaller. It takes more of them to cover the same length.", "الوحدة المطلوبة أصغر. نحتاج إلى وحدات أكثر للطول نفسه.")
    else:
        hint = tr("Cherche 4 côtés de même longueur et 4 angles droits.", "Look for 4 equal sides and 4 right angles.", "ابحث عن 4 أضلاع متساوية و4 زوايا قائمة.")
        explanation = tr("Le carré a 4 côtés égaux, 4 sommets et 4 angles droits.", "A square has 4 equal sides, 4 vertices and 4 right angles.", "للمربع 4 أضلاع متساوية و4 رؤوس و4 زوايا قائمة.")
        question = PROPERTY.get(kind, tr("Choisis le carré.", "Choose the square.", "اختر المربع."))
        if kind == "identify":
            shapes = list(FIGURES)
            random.shuffle(shapes)
            for option, shape in zip("abcd", shapes):
                label = option.upper()
                choices.append({"id": option, "label": tr(label, label, label)})
                visuals[option] = {"shape": shape, "turn": 45 if shape == "square" and candidate.context % 2 else 0}
            winners = [option for option, figure in visuals.items() if is_square(FIGURES[figure["shape"]])]
            if len(winners) != 1:
                raise ValueError("single-choice square exercise requires one valid square")
            answer = winners[0]
            traps = {option: SHAPE_HINTS[figure["shape"]] for option, figure in visuals.items() if option != answer}
            explanation = tr("Un carré tourné reste un carré : il garde 4 côtés égaux et 4 angles droits.", "A turned square stays a square: it still has 4 equal sides and 4 right angles.", "يبقى المربع مربعا عند تدويره: له 4 أضلاع متساوية و4 زوايا قائمة.")
        else:
            answer = 4
    if bonus:
        contexts = BONUS_CONTEXT[candidate.skill[0]]
        question = {lang: f"{contexts[candidate.context][lang]} · {question[lang]}" for lang in LOCALES}
    if choices:
        validate_choices(choices, str(answer))
    return {
        "exercise_id": uuid4().hex, "skill_id": candidate.skill, "level": level,
        "question": question, "answer_type": "choice" if choices else "integer", "choices": choices,
        "source": source, "answer": str(answer), "hint": hint, "explanation": explanation,
        "content_hash": hash_candidate(candidate), "visuals": visuals, "interaction": interaction, "traps": traps,
        "candidate": candidate.model_dump(),
    }


def validate_choices(choices, expected):
    if (not choices or sum(choice["id"] == expected for choice in choices) != 1
            or len({choice["id"] for choice in choices}) != len(choices)
            or any(len({choice["label"][lang].strip() for choice in choices}) != len(choices)
                   for lang in ("fr", "en", "ar"))):
        raise ValueError("invalid assessment choices")


def answer_value(answer_type, response):
    if answer_type == "decimal":
        if re.fullmatch(r"-?[0-9]{1,6}(?:[.,][0-9]{1,2})?", response):
            return Decimal(response.replace(",", "."))
    elif answer_type == "fraction":
        if re.fullmatch(r"-?[0-9]{1,6}(?:/[0-9]{1,6})?", response):
            try:
                return Fraction(response)
            except ZeroDivisionError:
                pass
    elif re.fullmatch(r"-?[0-9]{1,12}", response):
        return int(response)
    raise ValueError("invalid mathematical response")


def correct(exercise, response):
    if exercise["answer_type"] == "choice":
        if response not in {choice["id"] for choice in exercise["choices"]}:
            raise ValueError("unknown choice")
        return response == exercise["answer"]
    return answer_value(exercise["answer_type"], response) == answer_value(exercise["answer_type"], exercise["answer"])
