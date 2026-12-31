import { describe, expect, it } from 'vitest';
import {
  buildCandidateForms,
  editDistance,
  normalizeText,
  stripArabicDefiniteArticle,
} from '../shared/arabic.js';

describe('Arabic and multilingual normalization', () => {
  it('removes diacritics, tatweel, and normalizes alef/teh marbuta/alef maksura', () => {
    expect(normalizeText('الإِسْكَنْدَرِيَّة')).toBe('الاسكندريه');
    expect(normalizeText('مُحَمَّدٌ')).toBe('محمد');
    expect(normalizeText('مصرـــ')).toBe('مصر');
    expect(normalizeText('موسى')).toBe('موسي');
    expect(normalizeText('إبراهيم')).toBe('ابراهيم');
    expect(normalizeText('آسيا')).toBe('اسيا');
  });

  it('normalizes Arabic-Indic digits and Latin accents/case', () => {
    expect(normalizeText('فورمولا ١')).toBe('فورمولا 1');
    expect(normalizeText('São Paulo!')).toBe('sao paulo');
    expect(normalizeText('  Real   Madrid  ')).toBe('real madrid');
  });

  it('strips definite article "ال" for words of length >= 4', () => {
    expect(stripArabicDefiniteArticle('الرباط')).toBe('رباط');
    expect(stripArabicDefiniteArticle('الجزائر')).toBe('جزائر');
    expect(stripArabicDefiniteArticle('ال')).toBe('ال');
    expect(buildCandidateForms('الأهلي')).toContain('اهلي');
  });

  it('computes Damerau-Levenshtein edit distance accurately', () => {
    expect(editDistance('barcelona', 'barcelnoa')).toBe(1);
    expect(editDistance('اسبانيا', 'اسباناي')).toBe(1);
  });
});
