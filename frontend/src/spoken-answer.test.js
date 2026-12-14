import { describe, expect, it } from 'vitest';
import { spokenChoice, spokenMathAnswer, spokenNumber } from './spoken-answer';

const local = value => value;
const conversion = { kind: 'length_units', from_unit: 'dm', to_unit: 'cm' };
const answer = (text, locale, format = 'integer', interaction) =>
  spokenMathAnswer(text, locale, { answer_type: format, interaction, choices: [] }, local);

describe('bounded local speech answers', () => {
  it.each([
    ['fr', 'Seize.', '16'], ['fr', 'Quatre-vingt-dix', '90'], ['fr', 'Cinq mille', '5000'],
    ['fr', 'deux mille trois cent vingt et un', '2321'], ['en', 'three hundred and twenty-six', '326'],
    ['en', 'five thousand', '5000'], ['ar', 'سِتَّةَ عَشَرَ', '16'], ['ar', 'تسعون', '90'], ['ar', 'خمسة آلاف', '5000'],
    ['ar', 'مئة وعشرون', '120'], ['ar', '٩٠', '90'], ['fr', 'Mon code est seize', null],
    ['en', 'one thousand thousand', null], ['fr', 'Plus ou moins seize', null],
    ['fr', 'quarante-deux', '42'], ['en', 'forty-two', '42'], ['ar', 'اثنان وأربعون', '42'],
    ['fr', 'un million deux mille trois', '1002003'], ['en', 'two million and fifty', '2000050'],
    ['ar', 'مليونان وعشرون', '2000020'], ['fr', 'millions', null], ['ar', 'ملايين', null],
    ['fr', 'deux virgule zéro cinq', '2.05'], ['en', 'two point twenty-five', '2.25'], ['ar', 'اثنان فاصلة خمسة', '2.5'],
    ['fr', 'un sur deux', '1/2'], ['en', 'one over two', '1/2'], ['ar', 'واحد على اثنين', '1/2'],
    ['en', 'one over zero', null], ['fr', 'deux virgule deux virgule trois', null],
  ])('normalizes %s %s', (locale, text, expected) => {
    expect(spokenNumber(text, locale)).toBe(expected);
  });

  it('matches a spoken label without evaluating the answer', () => {
    const options = [{id: 'b', label: 'B'}, {id: 'a', label: 'A'}];
    expect(spokenChoice('Réponse A', 'fr', options, value => value)?.id).toBe('a');
    expect(spokenChoice('answer B', 'en', options, value => value)?.id).toBe('b');
    expect(spokenChoice('الإجابة أ', 'ar', options, value => value)?.id).toBe('a');
    expect(spokenChoice('probably A', 'en', options, value => value)).toBeNull();
  });

  it.each([
    ['fr', 'Dix', 'integer', '10'], ['en', 'Ten', 'integer', '10'], ['ar', 'عشرة', 'integer', '10'],
    ['fr', 'Trois virgule cinq', 'decimal', '3,5'], ['en', 'Three point five', 'decimal', '3.5'], ['ar', '٣٫٥', 'decimal', '3.5'],
    ['fr', 'Moins cinq', 'integer', '-5'], ['en', 'Negative five', 'integer', '-5'], ['ar', 'سالب خمسة', 'integer', '-5'],
    ['fr', '−3,05', 'decimal', '-3,05'], ['en', 'minus three quarters', 'fraction', '-3/4'], ['ar', 'ناقص ثلاثة فاصلة خمسة', 'decimal', '-3.5'],
    ['fr', 'Trois quarts', 'fraction', '3/4'], ['en', 'Three fourths', 'fraction', '3/4'], ['ar', 'ثلاثة أرباع', 'fraction', '3/4'],
    ['ar', 'نصف', 'fraction', '1/2'], ['ar', 'ثلثان', 'fraction', '2/3'], ['fr', '¾', 'fraction', '3/4'],
    ['ar', 'خمس', 'fraction', null], ['fr', '3 sur 0', 'fraction', null], ['en', 'three over zero', 'fraction', null],
    ['ar', '٣ / ٠', 'fraction', null], ['en', 'ten or eleven', 'integer', null],
    ['fr', 'trois virgule cinq', 'integer', null], ['en', 'three quarters', 'decimal', null], ['ar', 'سالب', 'integer', null],
  ])('formats %s %s as %s', (locale, text, format, expected) => {
    expect(answer(text, locale, format)).toBe(expected);
  });

  it.each([
    ['fr', '10 cm', '10'], ['fr', 'Dix centimètres.', '10'], ['fr', '10cm', '10'],
    ['en', 'Ten centimeters', '10'], ['en', 'Ten centimetres', '10'], ['ar', 'عَشَرَة سَنْتِيمِتْرَات', '10'], ['ar', '١٠سم', '10'],
    ['fr', 'Onze centimètres', '11'], ['en', 'Nine centimetres', '9'], ['ar', 'ناقص عشرة سنتيمترات', '-10'],
    ['fr', '1 dm', null], ['en', 'Ten millimeters', null], ['ar', '١٠ مم', null],
    ['fr', '10 cm ou 12 cm', null], ['fr', '10 centimètres carrés', null], ['en', 'Ten centimetres and a bit', null],
  ])('requires the target length unit for %s %s', (locale, text, expected) => {
    expect(answer(text, locale, 'integer', conversion)).toBe(expected);
  });

  it.each([
    ['fr', 'Dix kilogrammes', { kind: 'extended', course: 'M02', to: 'kg' }, '10'],
    ['en', 'Five millilitres', { kind: 'extended', course: 'M03', to: 'mL' }, '5'],
    ['ar', 'عشر دقائق', { kind: 'extended', course: 'M04', points: [10, 20] }, '10'],
    ['en', 'Two hours', { kind: 'extended', course: 'M04', points: [10, 20] }, null],
    ['en', 'Twelve square centimeters', { kind: 'extended', course: 'M05', unit: 'cm' }, '12'],
    ['fr', '12 cm', { kind: 'extended', course: 'M05', unit: 'cm' }, null],
    ['ar', '١٢ سم²', { kind: 'extended', course: 'M05', unit: 'cm' }, '12'],
    ['fr', 'Quatre centimètres', { kind: 'square_side' }, '4'],
    ['fr', '4 cm', undefined, null],
  ])('uses the exercise metadata for %s %s', (locale, text, visual, expected) => {
    expect(answer(text, locale, 'integer', visual)).toBe(expected);
  });

  it('keeps spoken numbers separate from option numbers', () => {
    const choices = [{id: 'a', label: '7'}, {id: 'b', label: '2'}, {id: 'c', label: '8'}];
    expect(spokenChoice('trois', 'fr', choices, local)).toBeNull();
    expect(spokenChoice('deux', 'fr', choices, local)?.id).toBe('b');
    expect(spokenChoice('choix trois', 'fr', choices, local)?.id).toBe('c');
    expect(answer('dix', 'fr', 'integer', { kind: 'choose_numbers', values: ['11', '12'] })).toBeNull();
  });
});
