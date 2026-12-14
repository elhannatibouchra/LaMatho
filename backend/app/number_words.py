"""Cardinal forms for lesson prompts in the project's numeric range."""
from num2words import num2words

AR_ONES = ("صفر", "واحد", "اثنان", "ثلاثة", "أربعة", "خمسة", "ستة", "سبعة", "ثمانية", "تسعة")
AR_TENS = ("", "عشرة", "عشرون", "ثلاثون", "أربعون", "خمسون", "ستون", "سبعون", "ثمانون", "تسعون")
AR_TEENS = ("عشرة", "أحد عشر", "اثنا عشر", "ثلاثة عشر", "أربعة عشر", "خمسة عشر",
            "ستة عشر", "سبعة عشر", "ثمانية عشر", "تسعة عشر")
AR_HUNDREDS = ("", "مائة", "مئتان", "ثلاثمائة", "أربعمائة", "خمسمائة", "ستمائة", "سبعمائة", "ثمانمائة", "تسعمائة")


def ar_under_hundred(number):
    if number < 10:
        return AR_ONES[number]
    if number < 20:
        return AR_TEENS[number - 10]
    tens, units = divmod(number, 10)
    return (AR_ONES[units] + " و" if units else "") + AR_TENS[tens]


def ar_under_thousand(number):
    hundreds, rest = divmod(number, 100)
    if not hundreds:
        return ar_under_hundred(rest)
    return AR_HUNDREDS[hundreds] + (" و" + ar_under_hundred(rest) if rest else "")


def ar_thousands(number):
    if number == 1:
        return "ألف"
    if number == 2:
        return "ألفان"
    hundreds, tail = divmod(number, 100)
    if hundreds and tail in {1, 2}:
        return ar_thousands(hundreds * 100) + " و" + ar_thousands(tail)
    if tail == 0:
        return ("مئتا" if number == 200 else AR_HUNDREDS[hundreds]) + " ألف"
    return ar_under_thousand(number) + (" آلاف" if 3 <= tail <= 10 else " ألفًا")


def spell_integer(number, locale):
    if not 0 <= number <= 999999:
        raise ValueError("number outside the lesson range")
    if locale != "ar":
        return num2words(number, lang=locale)
    thousands, rest = divmod(number, 1000)
    if not thousands:
        return ar_under_thousand(rest)
    return ar_thousands(thousands) + (" و" + ar_under_thousand(rest) if rest else "")
