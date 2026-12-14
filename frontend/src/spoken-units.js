const aliases = {
  mm: ['millimetre|millimetres', 'millimeter|millimeters|millimetre|millimetres', 'مليمتر|مليمترات|ملليمتر|ملليمترات|ميليمتر|ميليمترات'],
  cm: ['centimetre|centimetres', 'centimeter|centimeters|centimetre|centimetres', 'سنتيمتر|سنتيمترات|سنتيمترا|سنتيمتران|سنتيمترين|سنتمتر|سنتمترات'],
  dm: ['decimetre|decimetres', 'decimeter|decimeters|decimetre|decimetres', 'ديسيمتر|ديسيمترات|ديسمتر|ديسمترات'],
  m: ['metre|metres', 'meter|meters|metre|metres', 'متر|امتار|مترا|متران|مترين'],
  dam: ['decametre|decametres', 'decameter|decameters|decametre|decametres', 'ديكامتر|ديكامترات|ديكامتران'],
  hm: ['hectometre|hectometres', 'hectometer|hectometers|hectometre|hectometres', 'هكتومتر|هكتومترات'],
  km: ['kilometre|kilometres', 'kilometer|kilometers|kilometre|kilometres', 'كيلومتر|كيلومترات|كيلومترا|كيلومتران|كيلومترين'],
  mg: ['milligramme|milligrammes', 'milligram|milligrams', 'مليغرام|مليغرامات|ميليغرام|ميليغرامات|ملليغرام|مليجرام'],
  g: ['gramme|grammes', 'gram|grams|gramme|grammes', 'غرام|غرامات|غراما|غرامان|غرامين|جرام|جرامات'],
  kg: ['kilogramme|kilogrammes|kilo|kilos', 'kilogram|kilograms|kilo|kilos', 'كيلوغرام|كيلوغرامات|كيلو غرام|كيلوجرام|كيلوجرامات|كيلو جرام|كيلو'],
  mL: ['millilitre|millilitres', 'milliliter|milliliters|millilitre|millilitres', 'مليلتر|مليلترات|ملليلتر|ملليلترات|ميليلتر|مل'],
  cL: ['centilitre|centilitres', 'centiliter|centiliters|centilitre|centilitres', 'سنتيلتر|سنتيلترات|سنتي لتر'],
  dL: ['decilitre|decilitres', 'deciliter|deciliters|decilitre|decilitres', 'ديسيلتر|ديسيلترات|ديسي لتر'],
  L: ['litre|litres', 'liter|liters|litre|litres', 'لتر|لترات|لترا|لتران|لترين'],
  h: ['heure|heures|hr', 'hour|hours|hr|hrs', 'ساعة|ساعات|ساعتان|ساعتين'],
  min: ['minute|minutes', 'minute|minutes|mins', 'دقيقة|دقايق|دقيقتان|دقيقتين'],
  s: ['seconde|secondes|sec', 'second|seconds|sec|secs', 'ثانية|ثوان|ثواني|ثانيتان|ثانيتين'],
  cm2: ['centimetre carre|centimetres carres|cm carre|cm carres|cm 2',
    'square centimeter|square centimeters|square centimetre|square centimetres|cm squared|cm 2',
    'سنتيمتر مربع|سنتيمترات مربعة|سنتيمترا مربعا|سنتمتر مربع|cm 2'],
};

const languageIndex = { fr: 0, en: 1, ar: 2 };
const arabicSymbols = { mm: 'مم', cm: 'سم', dm: 'دسم', m: 'م', km: 'كم', mg: 'مغ', g: 'غ', kg: 'كغ',
  mL: 'مل', L: 'ل', h: 'س', min: 'د', s: 'ث', cm2: 'سم2' };

export function withoutAnswerUnit(text, locale, visual) {
  let unit;
  if (visual?.kind === 'length_units') unit = visual.to_unit;
  if (visual?.kind === 'square_side') unit = 'cm';
  if (visual?.kind === 'extended') {
    unit = visual.to || (visual.course === 'M05' ? 'cm2' : visual.course === 'M04' && visual.points ? 'min' : visual.unit);
  }
  if (!Object.hasOwn(aliases, unit)) return text;
  const symbol = unit.toLowerCase();
  const symbols = locale === 'ar' && arabicSymbols[unit] ? [symbol, arabicSymbols[unit]] : [symbol];
  const names = aliases[unit][languageIndex[locale]].split('|');
  const endings = [...symbols, symbol.split('').join(' '), ...names];
  for (const ending of endings) {
    if (text.endsWith(' ' + ending)) return text.slice(0, -ending.length).trimEnd();
  }
  // A written symbol may be glued to the digits, as in "10cm".
  for (const suffix of symbols) {
    if (text.endsWith(suffix) && /[0-9]$/.test(text.slice(0, -suffix.length))) {
      return text.slice(0, -suffix.length);
    }
  }
  return text;
}
