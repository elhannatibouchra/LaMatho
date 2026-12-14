import { describe, expect, it } from 'vitest';
import { readableDigits } from './api';
import { languages, resources } from './locales';

describe('trilingual content', () => {
  it('provides every interface key without non-ASCII decimal digits', () => {
    const reference = Object.keys(resources.fr.translation);
    for (const locale of Object.keys(languages)) {
      const translations = resources[locale].translation;
      expect(Object.keys(translations)).toEqual(reference);
      expect(JSON.stringify(translations)).not.toMatch(/[٠-٩۰-۹０-９]/);
      expect(Object.values(translations).every(Boolean)).toBe(true);
    }
  });

  it('normalizes Arabic, Persian and fullwidth input', () => {
    expect(readableDigits('٠١٢٣٤٥٦٧٨٩ ۰۱۲۳۴۵۶۷۸۹ ０１２３４５６７８９')).toBe('0123456789 0123456789 0123456789');
  });
});
