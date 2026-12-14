"""Validated concept lessons for the three V0.2.0 pilots."""
from .content import tr
from .math_engine import Candidate, UNIT_LADDER, UNIT_NAMES, UNITS, correct, fill, render

INTRO = {
    "join": tr("Tu réunis deux paniers. L’addition te dit combien de pommes tu as en tout.",
               "You put two baskets together. Addition tells you how many apples you have altogether.",
               "تجمع محتوى سلّتين. يخبرك الجمع بعدد التفاحات كلها."),
    "carry": tr("Quand on réunit 10 unités, on peut les ranger dans un paquet de 10. Ce paquet compte comme 1 dizaine. Dans le calcul posé, on appelle cela une retenue.",
                "Bundle every 10 ones into 1 ten. In a written addition, moving that bundle to the tens column is called carrying.",
                "حين تجتمع 10 آحاد، نكوّن منها حزمة واحدة في منزلة العشرات. في الجمع العمودي نسمّي ذلك الاحتفاظ."),
    "take": tr("Tu enlèves des billes d’une boîte. La soustraction te dit combien il en reste.",
               "You take some marbles out of a box. Subtraction tells you how many are left.",
               "تأخذ بعض الكرات من العلبة. يخبرك الطرح بعدد الكرات الباقية."),
    "exchange": tr("Tu dois donner des billes, mais il n’y en a pas assez en vrac. Ouvre un paquet de 10 et libère ses 10 billes. C’est un échange qui laisse le total intact.",
                   "You need to give away marbles, but there are too few loose ones. Open a bundle to free its 10 marbles. That exchange keeps the total the same.",
                   "عليك أن تعطي بعض الكرات، لكن الآحاد لا تكفي. افتح حزمة عشرية لتحصل على 10 آحاد. هذا التبديل لا يغيّر المجموع."),
    "square": tr("Pour choisir une dalle carrée, vérifie ses bords et ses coins. Un bord s’appelle un côté. Un coin où deux côtés se rejoignent s’appelle un sommet.",
                 "To pick a square tile, check its edges and corners. An edge is a side. A corner where two sides meet is a vertex.",
                 "لتختار بلاطة مربّعة، افحص حوافها وأركانها. الحافة ضلع، والنقطة التي يلتقي فيها ضلعان رأس."),
    "perimeter": tr("Tu veux mettre du ruban tout autour d’une dalle carrée. La longueur du tour s’appelle le périmètre.",
                    "You want to put ribbon all the way around a square tile. The distance around it is called the perimeter.",
                    "تريد وضع شريط حول بلاطة مربّعة. طول المسار حولها هو المحيط."),
    "smaller": tr("La longueur d’un trajet ne change pas si on la mesure autrement. Une petite unité doit être répétée davantage pour couvrir le même trajet.",
                  "A trip stays the same length when we measure it another way. It takes more small units to cover the same trip.",
                  "لا يتغيّر طول الطريق إذا غيّرنا وحدة القياس. نحتاج إلى وحدات صغيرة أكثر لتغطية الطريق نفسه."),
    "larger": tr("Si tu mesures une distance avec des unités plus grandes, il t’en faut moins. Imagine ranger de petits segments en paquets de 10.",
                 "With larger units, you need fewer of them for the same distance. Imagine grouping small lengths into bundles of 10.",
                 "عند استعمال وحدات أكبر نحتاج إلى عدد أقل منها للمسافة نفسها. تخيّل جمع المقاطع القصيرة في مجموعات من 10."),
}
TITLES = {
    "join": tr("Ajouter sans retenue", "Add without carrying", "الجمع دون احتفاظ"),
    "carry": tr("Former un paquet de 10", "Make a bundle of 10", "تكوين حزمة من 10"),
    "take": tr("Retirer sans échange", "Subtract without exchanging", "الطرح دون تبديل"),
    "exchange": tr("Ouvrir un paquet de 10", "Open a bundle of 10", "فتح حزمة من 10"),
    "square": tr("Reconnaître le carré", "Recognise a square", "التعرّف على المربّع"),
    "perimeter": tr("Mesurer le tour d’un carré", "Measure around a square", "قياس محيط المربّع"),
    "smaller": tr("Vers une unité plus petite", "To a smaller unit", "الانتقال إلى وحدة أصغر"),
    "larger": tr("Vers une unité plus grande", "To a larger unit", "الانتقال إلى وحدة أكبر"),
}
UNITS_TEXT = {
    "km": tr("Kilomètre · trajet entre quartiers", "Kilometre · a trip across town", "كيلومتر · مسافة بين حيّين"),
    "hm": tr("Hectomètre · 100 m sur une piste", "Hectometre · 100 m on a running track", "هكتومتر · 100 m على مضمار"),
    "dam": tr("Décamètre · 10 m dans la cour", "Decametre · 10 m across a playground", "ديكامتر · 10 m في الساحة"),
    "m": tr("Mètre · longueur d’un grand pas", "Metre · about one long step", "متر · نحو طول خطوة كبيرة"),
    "dm": tr("Décimètre · 10 cm sur une règle", "Decimetre · 10 cm on a ruler", "ديسيمتر · 10 cm على المسطرة"),
    "cm": tr("Centimètre · largeur d’un petit bouton", "Centimetre · width of a small button", "سنتيمتر · عرض زرّ صغير"),
    "mm": tr("Millimètre · petit trait de la règle", "Millimetre · a small mark on a ruler", "مليمتر · تدريجة صغيرة على المسطرة"),
}

def arithmetic_trace(operation, a, b):
    """All column steps, exchange counts and equations derive from the same operands."""
    positions = [10 ** i for i in range(max(len(str(a)), len(str(b))))]
    stages = []
    left = [a // place % 10 for place in positions]
    right = [b // place % 10 for place in positions]
    carry = 0
    sign = "+" if operation == "add" else "−"
    visual = {"kind": "integer_columns", "values": [str(a), str(b)], "operation": operation}
    arrange = tr("Pose les nombres l’un sous l’autre. Mets les unités dans la même colonne, à droite.",
                 "Write one number under the other. Put the ones in the same column on the right.",
                 "اكتب العددين أحدهما تحت الآخر، وضع الآحاد في العمود نفسه على اليمين.")
    stages.append({"text": arrange, "visual": visual, "equation": f"{a} {sign} {b}"})
    grouped = False
    for index, (place, y) in enumerate(zip(positions, right)):
        x = left[index]
        why = None
        exchange = None
        if operation == "add":
            total = x + y + carry
            terms = f"{x} + {y}" + (f" + {carry}" if carry else "")
            carry, digit = divmod(total, 10)
            if carry:
                grouped = True
                exchange = {"operation": operation, "before": total, "after": digit}
                why = fill(tr("Les {n} jetons font 1 paquet de 10 et {d} jetons seuls. Écris {d} ici et ajoute 1 dans la case de gauche.",
                              "The {n} counters make 1 bundle of 10 and {d} loose counters. Write {d} here and add 1 in the column to the left.",
                              "تكوّن القطع الـ {n} حزمة من 10 وتبقى {d} قطع. اكتب {d} هنا وأضف 1 إلى العمود على اليسار."), n=total, d=digit)
            equation = f"{terms} = {total}"
        else:
            if x < y:
                donor = next(j for j in range(index + 1, len(left)) if left[j])
                left[donor] -= 1
                for j in range(index + 1, donor):
                    left[j] = 9
                grouped = True
                exchange = {"operation": operation, "before": x, "after": x + 10}
                why = fill(tr("Dans cette colonne, {x} ne suffit pas pour retirer {y}. Ouvre 1 paquet de la colonne de gauche, en passant par les colonnes vides si besoin. Tu as {n} ici, et le total est le même.",
                              "There are too few to take {y} from {x}. Open 1 bundle from the left, passing through any empty columns. You now have {n} here and the total is unchanged.",
                              "لا تكفي {x} قطع لطرح {y}. افتح حزمة من اليسار، مرورًا بالأعمدة الفارغة عند الحاجة. صار هنا {n} وبقي المجموع نفسه."), x=x, y=y, n=x + 10)
                x += 10
            digit = x - y
            equation = f"{x} − {y} = {digit}"
        if not why:
            why = fill(tr("Dans la colonne de valeur {p}, le résultat tient dans une seule case. Écris {d}, puis passe à la colonne de gauche.",
                          "In the column worth {p}, the result fits in one box. Write {d}, then move to the left.",
                          "في المنزلة ذات القيمة {p}، يكفي موضع واحد. اكتب {d} وانتقل إلى اليسار."), p=place, d=digit)
        stage_visual = {**visual, "active": index}
        if exchange:
            stage_visual["exchange"] = exchange
        stages.append({"text": why, "visual": stage_visual, "equation": equation})
    result = a + b if operation == "add" else a - b
    reverse = f"{result} − {b} = {a}" if operation == "add" else f"{result} + {b} = {a}"
    stages.append({"text": tr("Vérifie avec le chemin inverse. Si tu retrouves le nombre de départ, les deux calculs vont ensemble.",
                              "Check by undoing the operation. If you get back to the starting number, the two calculations match.",
                              "تحقّق بالعملية العكسية. إذا عدت إلى العدد الأول، فالعمليتان متوافقتان."),
                   "visual": visual, "equation": f"{a} {sign} {b} = {result}", "verification": reverse})
    return stages, grouped


def jump_trace(operation, a, b):
    start, gap = (a, b) if operation == "add" else (b, a - b)
    first = gap // 10 * 10 if operation == "add" else min(gap, (-start) % 10)
    chunks = [first, gap - first]
    stages = []
    for chunk in filter(None, chunks):
        finish = start + chunk
        stages.append({"text": tr("Fais un saut de la taille indiquée. Compte la distance parcourue.",
                                  "Make a jump of the size shown. Count the distance travelled.",
                                  "اقفز بالمقدار المكتوب. احسب المسافة المقطوعة."),
                       "visual": {"kind": "pilot_jump", "start": start, "finish": finish, "jump": chunk},
                       "equation": f"{start} + {chunk} = {finish}"})
        start = finish
    result = a + b if operation == "add" else gap
    message = tr("L’arrivée donne le total.", "The landing point gives the total.", "نقطة الوصول هي المجموع.") if operation == "add" else tr(
        "Additionne les sauts. Leur longueur totale donne l’écart entre les deux nombres.",
        "Add your jumps. Their total length is the difference between the two numbers.",
        "اجمع القفزات. طولها الكلي هو الفرق بين العددين.")
    stages.append({"text": message, "equation": f"{a} {'+' if operation == 'add' else '−'} {b} = {result}"})
    return stages


OBJECTS = (
    tr("pommes", "apples", "تفّاحات"),
    tr("billes", "marbles", "كرات زجاجية"),
    tr("cubes", "blocks", "مكعّبات"),
    tr("cartes", "cards", "بطاقات"),
    tr("crayons", "pencils", "أقلام"),
    tr("jetons", "counters", "قطع عدّ"),
)


def arithmetic_story(operation, values, context):
    subject = OBJECTS[context]
    if operation == "add":
        text = tr("Tu comptes {a} {subject}. On t’en donne {b} de plus. Combien en as-tu ?",
                  "You count {a} {subject}. You get {b} more. How many do you have now?",
                  "لديك {a} من الأشياء ({subject}). تحصل على {b} أخرى. كم صار لديك؟")
    else:
        text = tr("Tu comptes {a} {subject}. Tu en donnes {b}. Combien t’en reste-t-il ?",
                  "You count {a} {subject}. You give away {b}. How many are left?",
                  "لديك {a} من الأشياء ({subject}). تعطي {b} منها. كم بقي لديك؟")
    return fill(text, a=values[0], b=values[1], subject=subject)


def conversion_trace(amount, origin, target):
    start, end = UNIT_LADDER.index(origin), UNIT_LADDER.index(target)
    direction = 1 if end > start else -1
    n = amount
    stages = []
    for position in range(start, end, direction):
        current, next_unit = UNIT_LADDER[position], UNIT_LADDER[position + direction]
        value = n * 10 if direction == 1 else n // 10
        reason = tr("Il faut 10 petites unités pour remplacer 1 grande unité. Multiplie le nombre par 10.",
                    "It takes 10 smaller units to replace 1 larger unit. Multiply the number by 10.",
                    "نحتاج إلى 10 وحدات صغيرة لتعويض وحدة كبيرة واحدة. اضرب العدد في 10.") if direction == 1 else tr(
                        "Groupe les unités par 10. Chaque groupe vaut 1 unité plus grande. Divise le nombre par 10.",
                        "Group the units into tens. Each group is 1 larger unit. Divide the number by 10.",
                        "اجمع الوحدات في مجموعات من 10. كل مجموعة تساوي وحدة أكبر واحدة. اقسم العدد على 10.")
        sign = "×" if direction == 1 else "÷"
        stages.append({"text": reason, "equation": f"{n} {current} {sign} 10 → {value} {next_unit}",
                       "visual": {"kind": "unit_ladder", "units": UNIT_LADDER, "from": current, "to": next_unit}})
        n = value
    stages[-1]["verification"] = f"{amount} {origin} = {n} {target}"
    return stages


def square_trace(side=None):
    if side is not None:
        return [
            {"text": tr("Suis un côté avec ton doigt. Le carré a 4 côtés de même longueur.",
                        "Trace one side with your finger. A square has 4 sides of the same length.",
                        "تتبّع ضلعًا بإصبعك. للمربّع 4 أضلاع متساوية الطول."),
             "visual": {"kind": "square_side", "side": side}},
            {"text": tr("Additionne les 4 longueurs. Tu peux aussi prendre 4 fois la longueur d’un seul côté.",
                        "Add the 4 lengths. You can also take 4 times the length of one side.",
                        "اجمع الأطوال الـ 4. ويمكن ضرب طول ضلع واحد في 4."),
             "visual": {"kind": "square_side", "side": side},
             "equation": f"{side} + {side} + {side} + {side} = {4 * side} cm", "verification": f"4 × {side} = {4 * side} cm"},
        ]
    return [
        {"text": tr("Suis les 4 côtés. Ils ont tous la même longueur.",
                    "Trace the 4 sides. They are all the same length.",
                    "تتبّع الأضلاع الـ 4. لها جميعًا الطول نفسه."),
         "visual": {"kind": "turn_square", "angle": 0}},
        {"text": tr("Pose le coin d’une feuille sur chaque sommet. Les 4 coins correspondent. Un coin ainsi formé est un angle droit.",
                    "Fit a corner of paper into each vertex. All 4 corners match. Each one is a right angle.",
                    "ضع ركن ورقة على كل رأس. تتطابق الأركان الـ 4. كل زاوية من هذا النوع زاوية قائمة."),
         "visual": {"kind": "turn_square", "angle": 0}},
        {"text": tr("Tourne la dalle. Ses 4 longueurs et ses 4 angles ne changent pas. Elle reste carrée.",
                    "Turn the tile. Its 4 lengths and 4 angles stay the same. It is still a square.",
                    "أدر البلاطة. لا تتغيّر أطوالها الـ 4 ولا زواياها الـ 4. تبقى مربّعة."),
         "visual": {"kind": "turn_square", "angle": 45}},
    ]


def concept_for(candidate, level, strategy=None):
    operation = candidate["kind"]
    values = candidate["values"]
    if operation in {"add", "subtract"}:
        stages, grouped = arithmetic_trace(operation, *values)
        key = ("carry" if grouped else "join") if operation == "add" else ("exchange" if grouped else "take")
        if strategy == "jumps":
            stages = jump_trace(operation, *values)
    elif operation == "convert":
        amount, origin, target = values
        stages = conversion_trace(amount, UNIT_NAMES[origin], UNIT_NAMES[target])
        key = "smaller" if UNITS[UNIT_NAMES[origin]] > UNITS[UNIT_NAMES[target]] else "larger"
    elif candidate["skill"].startswith("g01_"):
        key = "perimeter" if operation == "perimeter" else "square"
        stages = square_trace(values[0] if values else None)
    else:
        return None
    result = {"id": key, "title": TITLES[key], "introduction": INTRO[key], "stages": stages}
    if operation in {"add", "subtract"}:
        result["problem"] = arithmetic_story(operation, values, candidate["context"])
    return result


def candidate(skill, operation, *values):
    return Candidate(skill=skill, kind=operation, values=list(values), context=0)


def length(amount, origin, target):
    return candidate("m01_convert", "convert", amount, UNIT_NAMES.index(origin), UNIT_NAMES.index(target))


def lesson_samples(course, level):
    if course == "N02":
        scale = 10 ** (level - 1)
        return [
            (candidate("n02_add", "add", 24 * scale, 13 * scale), candidate("n02_add", "add", 32 * scale, 25 * scale)),
            (candidate("n02_add", "add", 27 * scale, 15 * scale), candidate("n02_add", "add", 38 * scale, 16 * scale)),
            (candidate("n02_sub", "subtract", 76 * scale, 32 * scale), candidate("n02_sub", "subtract", 65 * scale, 21 * scale)),
            (candidate("n02_sub", "subtract", 84 * scale, 68 * scale), candidate("n02_sub", "subtract", 73 * scale, 45 * scale)),
        ]
    if course == "G01":
        side = (5, 18, 64)[level - 1]
        return [(candidate("g01_properties", "identify"), candidate("g01_properties", "angles")),
                (candidate("g01_perimeter", "perimeter", side), candidate("g01_perimeter", "perimeter", side + 2))]
    if course == "M01":
        from .math_engine import PAIRS

        pairs = PAIRS[level - 1]
        featured = [("dm", "cm"), ("km", "m")] if level == 1 else []
        priority = {("dm", "cm"): 9, ("km", "m"): 5}
        result = []
        for origin, target in [*featured, *(pair for pair in pairs if pair not in featured)]:
            step = max(1, UNITS[target] // UNITS[origin])
            example = priority.get((origin, target), 2 * step)
            result.append((length(example, origin, target), length(3 * step, origin, target)))
        return result
    return []


def public_lesson(course, level):
    concepts = []
    for index, (example, practice) in enumerate(lesson_samples(course, level)):
        render(example, level, "algorithmic")  # Same domain and validators as a scored exercise.
        item = render(practice, level, "algorithmic")
        concept = concept_for(example.model_dump(), level)
        if course == "M01":
            _, origin, target = example.values
            concept["label"] = f"{UNIT_NAMES[origin]} → {UNIT_NAMES[target]}"
        concepts.append({**concept, "id": f"{level}.{index}",
                         "practice": {"question": item["question"], "interaction": item["interaction"]}})
    return {"level": level, "concepts": concepts, "units": UNITS_TEXT if course == "M01" else {}}


def lesson_exercise(course, key):
    level, index = map(int, key.split("."))
    samples = lesson_samples(course, level)
    if index >= len(samples):
        return None
    example, practice = samples[index]
    return render(example, level, "algorithmic"), render(practice, level, "algorithmic")


def check_lesson(course, key, value):
    example = lesson_exercise(course, key)
    if not example:
        return None
    item = example[1]
    success = correct(item, value)
    lesson = concept_for(item["candidate"], item["level"])
    return {"correct": success, "feedback": item["explanation"] if success else item["hint"],
            "recap": lesson["introduction"] if success else None}
