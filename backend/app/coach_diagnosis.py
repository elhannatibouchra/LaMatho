"""Turn exact answer patterns into tentative, actionable teaching cues."""
from .content import tr


PATTERNS = {
    'area_perimeter': ('.rows', tr('Compte les carrés à l’intérieur, rangée par rangée.',
                                  'Count the tiles inside, one row at a time.', 'عدّ المربعات داخل الشكل صفا بعد صف.')),
    'size_direction': ('.factor', tr('La quantité ne change pas. Une unité plus petite demande plus d’unités.',
                                    'The amount stays the same. You need more of a smaller unit.', 'الكمية ثابتة. الوحدة الأصغر تحتاج إلى عدد أكبر من الوحدات.')),
    'radius_diameter': ('.fold', tr('Repère le centre. Le rayon part du centre, le diamètre le traverse.',
                                   'Find the centre. A radius begins there and a diameter goes through it.', 'حدّد المركز. يبدأ نصف القطر من المركز ويمر القطر عبره.')),
    "carry": (".bundles", tr("Vérifie si 10 unités peuvent former une dizaine. Où placer cette dizaine ?",
                                "Check whether 10 ones make a ten. Where does that ten go?", "تحقّق إن كانت 10 آحاد تكوّن عشرة. أين تضع هذه العشرة؟")),
    "add_instead": (".groups", tr("Fais des groupes égaux et compte les objets dans tous les groupes.",
                                    "Make equal groups and count the objects across all of them.", "كوّن مجموعات متساوية وعدّ الأشياء فيها كلّها.")),
    "unit_factor": (".segments", tr("Compare les unités côte à côte. Compte les passages sur la règle.",
                                       "Compare the units side by side. Count the steps on the ruler.", "قارن الوحدات جنبًا إلى جنب وعدّ الخطوات على المسطرة.")),
    "perimeter": (".trace", tr("Suis le bord du carré avec ton doigt. Quelles longueurs parcours-tu ?",
                                   "Trace the boundary of the square. Which lengths do you go along?", "تتبّع محيط المربع بإصبعك. ما الأطوال التي تمرّ بها؟")),
    "inverse_fraction": (".strips", tr("Dessine les parts égales. Compte toutes les parts, puis seulement les parts choisies.",
                                          "Draw the equal parts. Count all the parts, then count only the chosen ones.", "ارسم الأجزاء المتساوية. عدّ كل الأجزاء ثم عدّ الأجزاء المختارة فقط.")),
}


def infer(exercise, latest):
    if not exercise or not exercise.get("candidate") or latest is None:
        return None
    candidate = exercise["candidate"]
    kind, numbers = candidate["kind"], candidate["values"]
    skill = exercise.get('skill_id') or candidate.get('skill', '')
    expected = str(exercise["answer"])
    if str(latest) == expected:
        return None
    if skill.startswith('m05') and latest == 2 * (numbers[0] + numbers[-1]):
        return 'area_perimeter'
    if skill == 'g04_measure' and latest == numbers[0]:
        return 'radius_diameter'
    if kind == 'unit_convert' and isinstance(latest, int) and (latest - numbers[0]) * (int(expected) - numbers[0]) <= 0:
        return 'size_direction'
    if kind == "add" and isinstance(latest, int) and any(
        int(a) + int(b) >= 10 for a, b in zip(*(reversed(str(value)) for value in numbers))
    ) and int(expected) - latest == 10:
        return "carry"
    if kind == "multiply" and latest == sum(numbers):
        return "add_instead"
    if kind == "convert" and isinstance(latest, int) and expected.isdigit() and (
        latest * 10 == int(expected) or latest == int(expected) * 10
    ):
        return "unit_factor"
    if kind == "perimeter" and latest == numbers[0] ** 2:
        return "perimeter"
    if exercise["answer_type"] == "fraction" and "/" in expected and str(latest) == "/".join(reversed(expected.split("/"))):
        return "inverse_fraction"
    return None
