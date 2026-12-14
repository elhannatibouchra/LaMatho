"""Retrieve approved-format content by the exact exercise, in a single language."""
from .content import tr
from . import premium
from .math_engine import Candidate, UNIT_NAMES, UNITS
from .pilot_lessons import INTRO, TITLES, UNITS_TEXT, concept_for


ADD = {
    "columns": tr("Aligne les unités, puis additionne cette colonne. Mets un éventuel paquet de 10 dans la colonne à gauche.",
                  "Line up the ones and add that column. Move any bundle of 10 to the column on the left.",
                  "حاذ الآحاد واجمع العمود. انقل كل حزمة من 10 إلى العمود الأيسر."),
    "bundles": tr("Réunis d’abord les jetons seuls. Dès que tu en as 10, attache-les en un paquet avant de compter les paquets.",
                  "Put the loose counters together. Bundle every 10 before you count the bundles.",
                  "اجمع القطع المنفردة أولًا. اربط كل 10 قطع في حزمة ثم عدّ الحزم."),
    "jumps": tr("Pars du premier nombre. Pour ajouter le second, saute d’abord ses dizaines, puis ses unités.",
                "Start at the first number. To add the second, jump its tens first and then its ones.",
                "ابدأ من العدد الأول. لإضافة الثاني، اقفز بعدد عشراته ثم بعدد آحاده."),
}
SUBTRACT = {
    "columns": tr("Aligne les chiffres. Compare d’abord les unités en haut et en bas. Si celles du haut ne suffisent pas, ouvre un paquet de 10.",
                  "Line up the digits. Compare the top and bottom ones. If there are too few on top, open a bundle of 10.",
                  "حاذ الأرقام. قارن الآحاد في الأعلى والأسفل. إذا لم تكفِ آحاد الأعلى، فافتح حزمة من 10."),
    "bundles": tr("Construis le nombre du haut avec des paquets et des jetons. Pour en retirer davantage, délie un paquet et garde ses 10 jetons.",
                  "Build the top number with bundles and counters. To take away more loose counters, open a bundle and keep its 10 counters.",
                  "مثّل العدد الأعلى بحزم وقطع. إذا احتجت إلى طرح قطع منفردة أكثر، افتح حزمة واحتفظ بقطعها الـ 10."),
    "jumps": tr("Pars du petit nombre. Fais des sauts jusqu’au grand. Additionne les sauts pour trouver l’écart.",
                "Start at the smaller number. Jump up to the bigger one. Add the jumps to find the difference.",
                "ابدأ بالعدد الأصغر واقفز حتى الأكبر. اجمع القفزات لتحسب الفرق."),
}
SQUARE = {
    "trace": tr("Suis les bords un par un. Compte les côtés, puis compare leurs longueurs.",
                "Trace the edges one at a time. Count the sides, then compare their lengths.",
                "تتبّع الحواف واحدة واحدة. عدّ الأضلاع ثم قارن أطوالها."),
    "corner": tr("Superpose un coin de feuille à chaque angle. Vérifie aussi que les côtés ont tous la même longueur.",
                 "Fit a corner of a sheet of paper into each angle. Also check that all the sides are the same length.",
                 "طابق ركن ورقة مع كل زاوية. تحقّق أيضًا من تساوي أطوال الأضلاع."),
    "rotate": tr("Imagine que tu tournes la figure. Ni la longueur de ses côtés ni les angles ne changent. Vérifie ces deux indices ensemble.",
                 "Imagine turning the shape. The side lengths and the angles both stay the same. Check both clues together.",
                 "تخيّل تدوير الشكل. لا تتغيّر أطوال الأضلاع ولا الزوايا. تحقّق من الأمرين معًا."),
}
LENGTH = {
    "smaller": tr("La case demandée représente une unité plus petite. Multiplie par 10 à chaque déplacement vers elle.",
                  "The destination is a smaller unit. Multiply by 10 for each step towards it.",
                  "المنزلة المطلوبة لوحدة أصغر. اضرب في 10 عند كل خطوة نحوها."),
    "larger": tr("La case demandée représente une unité plus grande. Regroupe par 10 et divise à chaque déplacement vers elle.",
                 "The destination is a larger unit. Group into tens and divide at each step towards it.",
                 "المنزلة المطلوبة لوحدة أكبر. اجمع كل 10 وحدات واقسم عند كل خطوة نحوها."),
}


def methods(candidate, level):
    if candidate["skill"] in premium.SKILL_COURSE:
        sheet = premium.sheet_for(Candidate.model_validate(candidate), level)
        if sheet:
            return {entry["id"]: entry["explanation"] for entry in sheet["methods"]}
    kind = candidate["kind"]
    if kind == "add":
        return ADD
    if kind == "subtract":
        return SUBTRACT
    if candidate["skill"] == "g01_properties":
        return SQUARE
    if kind == "convert":
        _, origin, target = candidate["values"]
        direction = "smaller" if UNITS[UNIT_NAMES[origin]] > UNITS[UNIT_NAMES[target]] else "larger"
        verify = tr("Vérifie le sens à l’envers. En revenant à l’unité de départ, tu dois retrouver le nombre du début.",
                    "Check in reverse. Going back to the first unit should give you the starting number.",
                    "تحقّق في الاتجاه المعاكس. عند الرجوع إلى وحدة البداية ينبغي أن تجد العدد الأول.")
        return {"table": LENGTH[direction], "bundle": INTRO[direction], "verify": verify}
    return None


def retrieve(candidate, level, locale):
    if not candidate:
        return None
    if candidate["skill"] in premium.SKILL_COURSE:
        validated = Candidate.model_validate(candidate)
        sheet = premium.sheet_for(validated, level)
        key = premium.matching_card(validated, level)
        if sheet and key:
            lesson, _, _ = premium.card(*key)
            return {"concept": lesson["title"][locale], "definition": sheet["definition"][locale],
                    "variant": lesson["variant"],
                    "misconceptions": [entry["description"][locale] for entry in sheet["misconceptions"]],
                    "methods": {method["id"]: method["explanation"][locale] for method in sheet["methods"]}}
    concept = concept_for(candidate, level)
    if not concept:
        return None
    notes = methods(candidate, level) or {}
    excerpt = {"concept": TITLES[concept["id"]][locale], "definition": INTRO[concept["id"]][locale],
               "methods": {key: value[locale] for key, value in notes.items()}}
    if candidate["kind"] == "convert":
        excerpt["units"] = [UNITS_TEXT[UNIT_NAMES[index]][locale] for index in candidate["values"][1:]]
    return excerpt
