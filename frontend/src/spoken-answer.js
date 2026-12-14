import { readableDigits } from './api';
import { withoutAnswerUnit } from './spoken-units';

function words(text) {
  return readableDigits(text).toLowerCase().normalize('NFKD').replace(/\p{M}/gu, '')
    .replace(/[ـ\u061c\u200e\u200f]/gu, '').replace(/(?<=\p{L})[-‐‑–—](?=\p{L})/gu, ' ')
    .trim().replace(/[.!؟?،]+$/u, '').trim().replace(/\s+/g, ' ');
}

const french = 'zero un deux trois quatre cinq six sept huit neuf dix onze douze treize quatorze quinze seize'.split(' ');
const english = 'zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen'.split(' ');
const arabic = ['صفر', 'واحد', 'اثنان', 'ثلاثة', 'اربعة', 'خمسة', 'ستة', 'سبعة', 'ثمانية', 'تسعة', 'عشرة'];
const arWomen = ['صفر', 'واحدة', 'اثنتان', 'ثلاث', 'اربع', 'خمس', 'ست', 'سبع', 'ثمان', 'تسع', 'عشر'];

function dictionary(locale) {
  const map = new Map();
  const add = (keys, value) => keys.forEach(key => map.set(words(key), value));
  if (locale === 'en') {
    english.forEach((name, index) => add([name], index));
    'twenty thirty forty fifty sixty seventy eighty ninety'.split(' ').forEach((name, index) => {
      add([name], (index + 2) * 10);
      for (let digit = 1; digit <= 9; digit++) add([name + ' ' + english[digit]], (index + 2) * 10 + digit);
    });
  } else if (locale === 'fr') {
    french.forEach((name, index) => add([name], index));
    add(['une'], 1);
    for (let n = 17; n < 20; n++) add(['dix ' + french[n - 10]], n);
    'vingt trente quarante cinquante soixante'.split(' ').forEach((name, index) => {
      add([name], (index + 2) * 10);
      for (let digit = 1; digit <= 9; digit++) add([name + (digit === 1 ? ' et ' : ' ') + french[digit]], (index + 2) * 10 + digit);
    });
    add(['quatre vingt', 'quatre vingts'], 80);
    for (let digit = 1; digit <= 19; digit++) {
      const name = digit < 17 ? french[digit] : 'dix ' + french[digit - 10];
      if (digit >= 10) add(['soixante ' + (digit === 11 ? 'et ' : '') + name], 60 + digit);
      add(['quatre vingt ' + name], 80 + digit);
    }
  } else {
    arabic.forEach((name, index) => add([name, arWomen[index]], index));
    add(['اثنين', 'اثنتين'], 2);
    add(['احد عشر', 'احدى عشرة'], 11);
    add(['اثنا عشر', 'اثني عشر', 'اثنتا عشرة', 'اثنتي عشرة'], 12);
    for (let digit = 3; digit <= 9; digit++) add([arabic[digit] + ' عشر', arWomen[digit] + ' عشرة'], 10 + digit);
    'عشرون ثلاثون اربعون خمسون ستون سبعون ثمانون تسعون'.split(' ').forEach((name, index) => {
      const tens = (index + 2) * 10;
      const variations = [name, name.slice(0, -2) + 'ين'];
      add(variations, tens);
      for (let digit = 1; digit <= 9; digit++) {
        add(variations.flatMap(ten => [arabic[digit], arWomen[digit]].flatMap(unit =>
          [unit + ' و' + ten, unit + ' و ' + ten])), tens + digit);
      }
    });
  }
  return map;
}

const under100 = {fr: dictionary('fr'), en: dictionary('en'), ar: dictionary('ar')};

function belowThousand(text, locale) {
  if (/^[0-9]{1,3}$/.test(text)) return Number(text);
  if (under100[locale].has(text)) return under100[locale].get(text);
  if (locale === 'ar') {
    const part = text.match(/^(م(?:ا)?ية|م(?:ا)?يتان|م(?:ا)?يتين|(?:ثلاث|اربع|خمس|ست|سبع|ثمان|تسع) ?م(?:ا)?ية)(?: و ?(.+))?$/);
    if (!part) return null;
    const prefix = part[1].split(/ ?م/)[0];
    const hundreds = prefix ? arWomen.indexOf(prefix) : /تان|تين/.test(part[1]) ? 2 : 1;
    const rest = part[2] ? under100.ar.get(part[2]) : 0;
    return hundreds > 0 && rest !== undefined ? hundreds * 100 + rest : null;
  }
  const parts = text.match(locale === 'fr' ? /^(?:(\S+) )?cents?(?: (.+))?$/ : /^(\S+) hundred(?: (?:and )?(.+))?$/);
  if (!parts) return null;
  const multiplier = parts[1] === 'a' || !parts[1] ? 1 : under100[locale].get(parts[1]);
  const rest = parts[2] ? under100[locale].get(parts[2]) : 0;
  return multiplier >= 1 && multiplier <= 9 && rest !== undefined ? multiplier * 100 + rest : null;
}

const scales = {fr: /\bmille\b/, en: /\bthousand\b/, ar: /(?:^| )(الفان|الفين|الاف|الف)(?= |$)/};
const millions = {fr: /\bmillions?\b/, en: /\bmillion\b/, ar: /(?:^| )(مليونان|مليونين|ملايين|مليونا|مليون)(?= |$)/};
const spokenSeparators = {fr: / (virgule|sur) /, en: / (point|over) /, ar: / (فاصلة|فاصل|على) /};
const negativeWords = {fr: /^(?:moins|negatif) /, en: /^(?:minus|negative) /, ar: /^(?:سالب|ناقص) /};

function scaledInteger(text, locale, scale, factor, remainder) {
  const match = text.match(scale[locale]);
  if (!match) return remainder(text, locale);
  const left = text.slice(0, match.index).trim();
  if (!left && /(?:millions|الاف|ملايين)$/.test(match[0])) return null;
  const right = text.slice(match.index + match[0].length).trim().replace(locale === 'ar' ? /^و ?/ : /^and /, '');
  const count = left && left !== 'a' ? belowThousand(left, locale) : /ان|ين/.test(match[0]) ? 2 : 1;
  const rest = right ? remainder(right, locale) : 0;
  return count && rest !== null && rest < factor ? count * factor + rest : null;
}

function thousands(text, locale) {
  return scaledInteger(text, locale, scales, 1000, belowThousand);
}

function spokenInteger(text, locale) {
  if (/^[0-9]{1,12}$/.test(text)) return text;
  const value = scaledInteger(text, locale, millions, 1000000, thousands);
  return value === null ? null : String(value);
}

const denominators = {
  fr: ['demi|demie|demis|demies', 'tiers', 'quart|quarts', 'cinquieme|cinquiemes', 'sixieme|sixiemes',
    'septieme|septiemes', 'huitieme|huitiemes', 'neuvieme|neuviemes', 'dixieme|dixiemes'],
  en: ['half|halves', 'third|thirds', 'quarter|quarters|fourth|fourths', 'fifth|fifths', 'sixth|sixths',
    'seventh|sevenths', 'eighth|eighths', 'ninth|ninths', 'tenth|tenths'],
  ar: ['نصف|انصاف', 'ثلث|اثلاث', 'ربع|ارباع', 'خمس|اخماس', 'سدس|اسداس', 'سبع|اسباع', 'ثمن|اثمان', 'تسع|اتساع', 'عشر|اعشار'],
};

function namedFraction(text, locale) {
  const space = text.lastIndexOf(' ');
  const numerator = space < 0 ? '' : text.slice(0, space);
  const noun = text.slice(space + 1);
  const dual = locale === 'ar' && !numerator && /(?:ان|ين)$/.test(noun);
  const word = dual ? noun.slice(0, -2) : noun;
  const index = denominators[locale].findIndex(entry => entry.split('|').includes(word));
  if (index < 0) return null;
  if (!numerator && locale !== 'ar') return null;
  // Some Arabic fraction nouns are also feminine cardinal numbers, e.g. خمس.
  if (!numerator && !dual && under100[locale].has(noun)) return null;
  const count = dual ? '2' : !numerator || locale === 'en' && numerator === 'a' ? '1' : spokenInteger(numerator, locale);
  return count === null ? null : count + '/' + (index + 2);
}

function unsignedNumber(text, locale) {
  if (/^[0-9]{1,12}$/.test(text)) return text;
  if (/^[0-9]{1,6}[.,٫][0-9]{1,2}$/.test(text)) return text.replace(/[,٫]/, '.');
  const ratio = text.match(/^([0-9]{1,6})\s*[\/⁄]\s*([0-9]{1,6})$/);
  if (ratio) return Number(ratio[2]) > 0 ? ratio[1] + '/' + ratio[2] : null;
  const [left, separator, right, extra] = text.split(spokenSeparators[locale]);
  if (!separator) return spokenInteger(text, locale) ?? namedFraction(text, locale);
  if (!right || extra) return null;
  const whole = spokenInteger(left, locale);
  if (whole === null) return null;
  if (['sur', 'over', 'على'].includes(separator)) {
    const denominator = spokenInteger(right, locale);
    return Number(denominator) > 0 ? whole + '/' + denominator : null;
  }
  const digits = right.split(' ').map(word => spokenInteger(word, locale));
  const decimal = digits.length <= 2 && digits.every(digit => /^[0-9]$/.test(digit)) ? digits.join('') : spokenInteger(right, locale);
  return /^[0-9]{1,2}$/.test(decimal) ? whole + '.' + decimal : null;
}

export function spokenNumber(raw, locale, visual) {
  const text = withoutAnswerUnit(words(raw), locale, visual);
  const sign = text.match(/^(?:[-−]\s*)/) || text.match(negativeWords[locale]);
  const number = unsignedNumber(sign ? text.slice(sign[0].length) : text, locale);
  return number !== null && sign ? '-' + number : number;
}

export function spokenChoice(raw, locale, choices, local, visual) {
  const text = words(raw);
  const letter = text.match(/^(?:(?:reponse|answer|الاجابة|الجواب) )?([a-d]|[ابجد])$/);
  if (letter) {
    const value = letter[1];
    const index = /^[a-d]$/.test(value) ? 'abcd'.indexOf(value) : 'ابجد'.indexOf(value);
    return choices.find(choice => choice.id.toLowerCase() === 'abcd'[index]) || choices[index];
  }
  const direct = choices.filter(choice => words(local(choice.label)) === text);
  if (direct.length === 1) return direct[0];
  const position = text.match(/^(?:option|choix|الخيار) (.+)$/);
  if (position) {
    const number = spokenNumber(position[1], locale);
    return /^[1-4]$/.test(number || '') ? choices[Number(number) - 1] ?? null : null;
  }
  const number = spokenNumber(raw, locale, visual);
  const matching = number === null ? [] : choices.filter(choice => spokenNumber(local(choice.label), locale, visual) === number);
  return matching.length === 1 ? matching[0] : null;
}

const formats = {
  integer: /^-?[0-9]{1,12}$/,
  decimal: /^-?[0-9]{1,6}(?:\.[0-9]{1,2})?$/,
  fraction: /^-?[0-9]{1,6}(?:\/[0-9]{1,6})?$/,
};

export function spokenMathAnswer(raw, locale, question, local) {
  const visual = question.interaction;
  if (question.choices.length) return spokenChoice(raw, locale, question.choices, local, visual)?.id ?? null;
  if (locale === 'ar' && question.answer_type === 'fraction' && /^(?:خمس|سبع|تسع|عشر)$/.test(words(raw))) return null;
  const number = spokenNumber(raw, locale, visual);
  if (number === null || number.length > 12 || !formats[question.answer_type]?.test(number)) return null;
  if (visual?.kind === 'choose_numbers' && !visual.values.includes(number)) return null;
  return locale === 'fr' && question.answer_type === 'decimal' ? number.replace('.', ',') : number;
}
