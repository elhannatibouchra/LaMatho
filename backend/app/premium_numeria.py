"""Validated representations and intermediate questions for the Numeria lessons."""
from math import lcm

from .content import tr
from .math_engine import PLACES, fill, parts_of

SKILLS = {
    "n01_read", "n01_place", "n01_compose", "n01_compare",
    "n03_multiply", "n03_divide", "n04_compare", "n04_calculate",
    "n05_compare", "n05_calculate",
}


def fixed(value, scale):
    return f"{value // 100}.{value % 100:02d}" if scale == 100 else str(value)


def column_visual(candidate):
    """The integer state also represents decimal arithmetic in cents of a unit."""
    a, b = candidate.values
    scale = 100 if candidate.kind.startswith("decimal_") else 1
    operation = candidate.kind.removeprefix("decimal_")
    width = max(3 if scale == 100 else 1, len(str(a)), len(str(b)))
    left = [a // 10 ** i % 10 for i in range(width)]
    right = [b // 10 ** i % 10 for i in range(width)]
    states, digits = [], []
    carry = 0
    for i, y in enumerate(right):
        before, incoming, transfers = left.copy(), carry, []
        if operation == "add":
            carry, digit = divmod(left[i] + y + carry, 10)
        else:
            if left[i] < y:
                donor = next(j for j in range(i + 1, width) if left[j])
                for origin in range(donor, i, -1):
                    source = left.copy()
                    left[origin] -= 1
                    left[origin - 1] += 10
                    transfers.append({"from_column": origin, "to_column": origin - 1, "before": source, "after": left.copy()})
            digit = left[i] - y
        digits.append(digit)
        states.append({"index": i, "place": 10 ** i, "left_before": before, "left_after": left.copy(),
                       "right": right, "x": left[i], "y": y, "carry_in": incoming, "carry_out": carry,
                       "transfers": transfers, "digit": digit, "result_digits": digits.copy()})
    return {"kind": "decimal_columns" if scale == 100 else "integer_columns", "values": [fixed(a, scale), fixed(b, scale)],
            "operation": operation, "trace_version": 2, "scale": scale, "states": states, "visible_step": -1}


def multiplication_steps(a, b):
    """Each row is one base-10 partial product, with carries matching its right-to-left calculation."""
    rows = []
    for index, digit in enumerate(map(int, reversed(str(b)))):
        carry, columns = 0, []
        for column in map(int, reversed(str(a))):
            incoming = carry
            carry, result = divmod(column * digit + incoming, 10)
            columns.append({"left": column, "right": digit, "carry_in": incoming, "carry_out": carry, "digit": result})
        rows.append({"place": 10 ** index, "amount": a * digit * 10 ** index, "columns": columns})
    return {"kind": "multiplication_columns", "values": [a, b], "rows": rows, "result": a * b}


def fraction_visual(values, kind, method):
    n, a, m, b = values
    denominator = lcm(a, b)
    return {"kind": "fraction_line" if method in {"line", "line_steps"} else "fraction_pair",
            "values": [f"{n}/{a}", f"{m}/{b}"], "operation": kind,
            "common_denominator": denominator, "common_numerators": [n * (denominator // a), m * (denominator // b)]}


def number_line(values, **fields):
    return {"kind": "number_line", "values": values, **fields}


def topic_steps(candidate, item, method, explanation):
    kind, values = candidate.kind, candidate.values
    method = method.rsplit(".", 1)[-1]
    finish = {"text": item["explanation"]}
    opening = {"text": explanation}
    if candidate.skill.startswith("n01_"):
        return integer_steps(kind, values, item, method, opening, finish)
    if candidate.skill.startswith("n03_"):
        return group_steps(kind, values, item, method, opening, finish)
    if candidate.skill.startswith("n04_"):
        return fraction_steps(kind, values, method, opening, finish)
    return decimal_steps(candidate, method, opening, finish)


def integer_steps(kind, values, item, method, opening, finish):
    number = values[0]
    if kind in {"min", "middle", "max"}:
        smallest, *_, largest = sorted(values)
        cards = {"kind": "number_cards", "values": values}
        opening["visual"] = cards
        first = tr("Quel nombre est le plus petit dans ces cartes ?", "Which of these cards has the smallest number?",
                   "أيّ بطاقة تحمل أصغر عدد؟")
        visual = number_line(values, highlight=smallest)
        if method == "pair_sort":
            pair = values[:2]
            smallest = min(pair)
            first = fill(tr("Commence par comparer {a} et {b}. Quel est le plus petit ?",
                            "Compare {a} and {b} first. Which is smaller?", "قارن أولًا {a} و{b}. أيهما أصغر؟"), a=pair[0], b=pair[1])
            visual = {"kind": "number_cards", "values": pair, "ordered": sorted(pair)}
        elif method == "left_digits":
            visual = {"kind": "place_digits", "digits": str(smallest), "parts": parts_of(smallest)}
        first_step = {"text": explanation_for(method, opening["text"]), "visual": visual}
        end_prompt = item["question"] if kind != "min" or method == "pair_sort" else tr(
            "Et quelle carte a le plus grand nombre ?", "And which card has the largest number?", "وأي بطاقة تحمل أكبر عدد؟")
        end_answer = largest if kind == "min" and method != "pair_sort" else item["answer"]
        finish["visual"] = number_line(values, highlight=int(item["answer"]))
        return opening, [(first, smallest, first_step), (end_prompt, end_answer, finish)]
    digit_column = values[1] if len(values) > 1 else max(place for place in PLACES if place <= max(number, 1))
    digit = number // digit_column % 10
    table = {"kind": "place_digits", "digits": str(number), "highlight_place": digit_column}
    if method in {"bundles", "sum", "expanded", "split_groups", "reverse"}:
        table["parts"] = parts_of(number)
    finish["visual"] = table
    if method == "dictation":
        return opening, [(item["question"], number, finish)]
    if kind == "compose":
        expression = " + ".join(map(str, parts_of(number)))
        opening["visual"] = {"kind": "number_cards", "values": parts_of(number)}
        first = fill(tr("Dans {expression}, quel est le plus grand paquet de valeur ?",
                        "In {expression}, which place-value amount is greatest?",
                        "في {expression}، ما أكبر قيمة منزلية؟"), expression=expression)
        if method == "reverse":
            first = fill(tr("Le paquet vaut {amount}. Combien de groupes de {place} contient-il ?",
                            "The amount is {amount}. How many groups of {place} does it contain?",
                            "القيمة هي {amount}. كم مجموعة من {place} فيها؟"), amount=digit * digit_column, place=digit_column)
        first_answer = digit if method == "reverse" else digit * digit_column
    else:
        if kind != "read":
            opening["visual"] = {"kind": "place_digits", "digits": str(number)}
        first = fill(tr("Quel chiffre compte les groupes de {place} ?",
                        "Which digit counts the groups of {place}?", "أيّ رقم يعدّ مجموعات {place}؟"), place=digit_column)
        first_answer = digit
        if method in {"bundles", "split_groups"}:
            first = fill(tr("Quel nombre obtient-on avec {digit} groupes de {place} ?",
                            "What number is made of {digit} groups of {place}?",
                            "ما العدد المؤلّف من {digit} مجموعات من {place}؟"), digit=digit, place=digit_column)
            first_answer = digit * digit_column
        elif kind == "read":
            first = fill(tr("Dans le nombre que tu entends, combien de groupes de {place} ?",
                            "In the number you hear, how many groups of {place}?",
                            "في العدد الذي تسمعه، كم مجموعة من {place}؟"), place=digit_column)
            first = {locale: item["question"][locale] + " " + first[locale] for locale in first}
    return opening, [(first, first_answer, {"text": opening["text"], "visual": table}),
                     (item["question"], item["answer"], finish)]


def explanation_for(method, fallback):
    if method == "pair_sort":
        return tr("Garde cette première paire dans l’ordre et compare l’autre carte.",
                  "Keep this first pair in order and compare the other card.", "رتّب هاتين البطاقتين ثم قارن البطاقة الأخرى.")
    return fallback


def group_steps(kind, values, item, method, opening, finish):
    a, b = values[:2]
    if kind == "multiply":
        opening["visual"] = {"kind": "array_grid" if method == "array" else "group_calculation",
                             "values": [a, b], "operation": kind, "rows": a, "columns": b}
        stage = {"text": opening["text"], "visual": opening["visual"]}
        if method == "split_product":
            part = b % 10
            prompt = fill(tr("Calcule d’abord {a} × {part}.", "First work out {a} × {part}.", "احسب أولًا {a} × {part}."),
                          a=a, part=part)
            count = a * part
            stage["visual"] = multiplication_steps(a, b) | {"visible": 1}
        elif method == "array":
            prompt, count = tr("Combien y a-t-il de rangées ?", "How many rows are there?", "كم صفًا يوجد؟"), a
        else:
            prompt, count = tr("Combien d’objets contient un groupe ?", "How many objects are in one group?",
                               "كم عنصرًا في مجموعة واحدة؟"), b
        finish["visual"] = multiplication_steps(a, b) if method == "split_product" else stage["visual"]
        return opening, [(prompt, count, stage), (item["question"], item["answer"], finish)]
    quotient, remainder = divmod(a, b)
    view = {"kind": "group_calculation", "operation": kind, "values": [a, b]}
    opening["visual"] = view
    finish["visual"] = {**view, "quotient": quotient, "remainder": remainder, "sharing": method == "sharing"}
    if method == "inverse":
        used = b * quotient
        question = fill(tr("Avec {q} groupes de {b}, combien d’objets sont utilisés ?",
                           "With {q} groups of {b}, how many objects are used?",
                           "إذا كوّنا {q} مجموعات من {b}، فكم عنصرًا استعملنا؟"), q=quotient, b=b)
        stage = {"text": opening["text"], "visual": number_line([0, used] + ([a] if remainder else []))}
        return opening, [(question, used, stage), (item["question"], item["answer"], finish)]
    prompt = (fill(tr("Si on partage {a} objets entre {b} enfants, combien en reçoit chacun ?",
                      "If {a} objects are shared among {b} children, how many does each get?",
                      "إذا وزّعنا {a} عنصرًا على {b} أطفال، فكم يأخذ كل طفل؟"), a=a, b=b) if method == "sharing" else
              fill(tr("Avec {a} objets, combien de groupes de {b} peut-on remplir ?",
                      "With {a} objects, how many groups of {b} can you fill?",
                      "من {a} عنصرًا، كم مجموعة من {b} يمكن ملؤها؟"), a=a, b=b))
    leftover = tr("Combien d’objets restent sans groupe ?", "How many objects are left over?", "كم عنصرًا تبقّى؟")
    partial = finish["visual"] | {"remainder": None}
    return opening, [(prompt, quotient, {"text": opening["text"], "visual": partial}), (leftover, remainder, finish)]


def fraction_steps(kind, values, method, opening, finish):
    view = fraction_visual(values, kind, method)
    opening["visual"] = view
    denominator = view["common_denominator"]
    left, right = view["common_numerators"]
    if method in {"line", "line_steps"}:
        prompt = tr("Quel est le plus petit nombre de parts égales pour placer les deux fractions sur la même droite ?",
                    "What is the fewest equal parts you need to place both fractions on the same line?",
                    "ما أقل عدد من الأجزاء المتساوية اللازمة لتمثيل الكسرين على المستقيم نفسه؟")
    else:
        prompt = tr("Recoupe les morceaux sans déplacer les bords. Quel est le plus petit nombre de parts de même taille par bande ?",
                    "Split the pieces without moving their edges. What is the fewest same-sized pieces each strip can have?",
                    "قسّم القطع من دون تغيير حدودها. ما أقل عدد من الأجزاء المتساوية الحجم في كل شريط؟")
    common = view | {"common": True}
    step = {"text": opening["text"], "visual": common}
    if kind == "compare_fraction":
        question = tr("Quel est le plus grand des deux nombres de parts coloriées ?",
                      "Enter the greater of the two counts of shaded parts.",
                      "ما العدد الأكبر من الأجزاء الملوّنة في الشكلين؟")
        answer = max(left, right)
    else:
        question = tr("Combien de parts reste-t-il après le retrait ?", "How many parts are left after taking away?",
                      "كم جزءًا يبقى بعد الطرح؟") if kind == "fraction_subtract" else tr(
            "Combien de parts de cette taille obtient-on en les réunissant ?", "How many parts of this size are there altogether?",
            "كم قطعة من هذا الحجم نحصل عليها عند ضمّها؟")
        answer = left - right if kind == "fraction_subtract" else left + right
        common = common | {"result_parts": answer}
    finish["visual"] = common
    return opening, [(prompt, denominator, step), (question, answer, finish)]


def decimal_steps(candidate, method, opening, finish):
    a, b = candidate.values
    values = [fixed(a, 100), fixed(b, 100)]
    comparison = candidate.kind == "compare_decimal"
    grid = {"kind": "hundred_grid", "values": values, "hundredths": [a, b]}
    if method in {"align", "decimal_columns"} and not comparison:
        trace = column_visual(candidate)
        opening["visual"] = trace
        points = []
        for i, column in enumerate(trace["states"]):
            adding = trace["operation"] == "add"
            x = column["x"] + column["carry_in"] if adding else column["x"]
            expression = f"{x} {'+' if adding else '−'} {column['y']}"
            prompt = fill(tr("Dans cette colonne, combien font {expression} ?",
                             "In this column, what is {expression}?", "في هذه المنزلة، كم يساوي {expression}؟"),
                          expression=expression)
            expected = x + column["y"] if adding else x - column["y"]
            text = finish["text"] if i == len(trace["states"]) - 1 else opening["text"]
            points.append((prompt, expected, {"text": text, "visual": trace | {"visible_step": i}}))
        return opening, points
    if method in {"money", "decimal_line"}:
        view = number_line([a, b], labels=values)
    elif method == "decimal_columns":
        view = {"kind": "decimal_columns", "values": values, "operation": candidate.kind}
    else:
        view = grid
    opening["visual"] = view
    finish["visual"] = view
    first = fill(tr("Combien de centièmes représentent {amount} ?",
                    "How many hundredths make {amount}?", "كم جزءًا من مئة يمثّل {amount}؟"), amount=values[0])
    if comparison:
        second = tr("Quel est le plus grand nombre de centièmes entre les deux quantités ?",
                    "What is the greater count of hundredths in the two amounts?",
                    "ما العدد الأكبر لأجزاء المئة بين الكميتين؟")
        result = max(a, b)
    else:
        adding = candidate.kind == "decimal_add"
        second = fill(tr("Calcule {exp} centièmes. Combien en obtiens-tu ?",
                         "Work out {exp} hundredths. How many do you get?",
                         "احسب {exp} جزءًا من مئة. كم تحصل؟"), exp=f"{a} {'+' if adding else '−'} {b}")
        result = a + b if adding else a - b
    return opening, [(first, a, {"text": opening["text"], "visual": grid}), (second, result, finish)]
