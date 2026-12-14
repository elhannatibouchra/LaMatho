"""Teaching methods and exercise facts anchored to validated mathematics."""
from .content import tr

ORDER_METHODS = {
    "place_order": tr(
        "Commence par comparer le nombre de chiffres. En cas d’égalité, compare les chiffres de gauche à droite. Repère la position demandée.",
        "First compare how many digits the numbers have. If they match, compare digits from left to right. Find the requested position.",
        "قارن عدد الأرقام أولًا. عند التساوي، قارن الأرقام من اليسار إلى اليمين وحدّد الموضع المطلوب."),
    "number_line": tr(
        "Place les nombres sur une droite graduée, du plus petit à gauche au plus grand à droite.",
        "Put the numbers on a number line, from smallest on the left to largest on the right.",
        "ضع الأعداد على مستقيم مدرّج من الأصغر يسارًا إلى الأكبر يمينًا."),
    "progressive_order": tr(
        "Écris d’abord le plus petit nombre. Parmi ceux qui restent, cherche le prochain plus petit. Lis la liste dans l’ordre.",
        "Write the smallest number first. From the numbers left, find the next smallest. Read them in order.",
        "اكتب العدد الأصغر أولًا. اختر من الباقي الأصغر التالي، ثم اقرأ الأعداد بالترتيب."),
    "endpoints": tr(
        "Cherche les deux extrémités du classement, le minimum et le maximum. Repère ensuite la position demandée.",
        "Find both ends of the ordering, the minimum and maximum. Then locate the position asked for.",
        "حدّد طرفَي الترتيب، الأصغر والأكبر، ثم ابحث عن الموضع المطلوب."),
}
FRACTION_CALCULATIONS = {
    "pizza": tr("Trace deux pizzas de même taille. Redécoupe les parts pour comparer des morceaux de même taille, puis ajoute ou retire les parts.",
                "Draw two pizzas of the same size. Recut them into equal-sized pieces, then add or remove pieces.",
                "ارسم بيتزتين بالحجم نفسه. أعد تقسيمهما إلى قطع متساوية، ثم أضف القطع أو اطرحها."),
    "beads": tr("Représente le tout par le même nombre de billes. Compte les billes marquées pour ajouter ou retirer une fraction.",
                "Use the same number of beads for each whole. Count the marked beads to add or remove a fraction.",
                "استعمل العدد نفسه من الخرز لتمثيل كل وحدة. عدّ الخرز المعلّم لإضافة كسر أو طرحه."),
    "chocolate": tr("Dessine des tablettes identiques. Partage-les en carrés égaux avant d’ajouter ou de retirer des carrés.",
                    "Draw identical chocolate bars. Divide them into equal squares before adding or removing squares.",
                    "ارسم ألواح شوكولاتة متماثلة وقسّمها إلى مربعات متساوية قبل الإضافة أو الطرح."),
    "line": tr("Gradue la droite avec un pas commun. Avance pour une addition et recule pour une soustraction.",
              "Mark a number line in equal steps. Move forward to add and backwards to subtract.",
              "درّج المستقيم بخطوات متساوية. تقدّم عند الجمع وتراجع عند الطرح."),
}
SQUARE_PERIMETER = {
    "trace": tr("Fais le tour du carré et additionne les 4 côtés.", "Trace the square and add its 4 sides.", "تتبّع محيط المربع واجمع أطوال أضلاعه الـ 4."),
    "groups": tr("Le côté est répété 4 fois. Calcule 4 fois sa longueur.", "The side repeats 4 times. Multiply its length by 4.", "يتكرّر الضلع 4 مرات. اضرب طوله في 4."),
    "pairs": tr("Additionne les deux côtés opposés. Double cette somme pour compter les 4 côtés.", "Add two opposite sides. Double the sum to cover all 4 sides.", "اجمع ضلعين متقابلين، ثم ضاعف المجموع لحساب الأضلاع الـ 4."),
}
SKILL_OVERRIDES = {
    "n01_compare": ORDER_METHODS,
    "n04_calculate": FRACTION_CALCULATIONS,
    "g01_perimeter": SQUARE_PERIMETER,
}
STYLE_FILTERS = {
    "n01_read": {"groups", "columns", "parts"},
    "n01_place": {"groups", "columns", "parts"},
    "n01_compose": {"groups", "columns", "parts"},
    "n03_multiply": {"groups", "jumps", "check"},
}


def styles_for(skill, course_styles):
    if skill in SKILL_OVERRIDES:
        return SKILL_OVERRIDES[skill]
    allowed = STYLE_FILTERS.get(skill, course_styles)
    return {key: text for key, text in course_styles.items() if key in allowed}


def exercise_facts(exercise, locale, expected, response=None):
    """Only questions rendered by the engine and filtered mathematical answers are accepted."""
    candidate = exercise.get("candidate")
    facts = {
        "operation": candidate["kind"] if candidate else None,
        "parameters": candidate["values"] if candidate else [],
        "question": exercise["question"][locale],
        "answer_type": exercise["answer_type"],
        "expected": expected,
    }
    if response is not None:
        facts["response"] = response
    if exercise.get("choices"):
        facts["choices"] = {choice["id"]: choice["label"][locale] for choice in exercise["choices"]}
        if exercise.get("visuals"):
            facts["figures"] = exercise["visuals"]
    elif (exercise.get("interaction") or {}).get("kind") == "choose_numbers":
        facts["choices"] = exercise["interaction"]["values"]
    return facts
