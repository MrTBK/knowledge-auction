import fs from 'node:fs';
import path from 'node:path';
import { describe, expect, it } from 'vitest';
import { normalizeText } from '../shared/arabic.js';
import { Question } from '../shared/types.js';

describe('Verified Global Question Bank Factual, Structural & Geographic Audit', () => {
  const bankPath = path.resolve(process.cwd(), 'data', 'question_bank.json');
  const reportPath = path.resolve(process.cwd(), 'data', 'question_quality_report.json');
  const geoReportPath = path.resolve(process.cwd(), 'data', 'geo_distribution_report.json');

  it('contains >= 61 categories including the 12 automotive/motorsport categories', () => {
    const data = JSON.parse(fs.readFileSync(bankPath, 'utf-8'));
    const ids = new Set<string>(data.categories.map((c: { id: string }) => c.id));
    expect(data.categories.length).toBeGreaterThanOrEqual(61);
    for (const req of [
      'cars-automobiles',
      'car-brands',
      'car-models',
      'supercars-hypercars',
      'classic-cars',
      'electric-vehicles',
      'automotive-technology',
      'motorsports',
      'f1-teams-drivers',
      'motorcycle-brands-models',
      'automotive-history',
      'engines-mechanical',
    ]) {
      expect(ids.has(req)).toBe(true);
    }
  });

  it('ensures every active question is VERIFIED, source-backed, non-lexical, unique, and has >= 8 distinct answers', () => {
    const data = JSON.parse(fs.readFileSync(bankPath, 'utf-8'));
    const questions = data.questions as Question[];
    expect(questions.length).toBeGreaterThan(4000);

    const seenPrompts = new Set<string>();
    for (const q of questions) {
      expect(q.promptAr.startsWith('كم تقدر تذكر ')).toBe(true);
      expect(q.promptAr.endsWith('؟')).toBe(true);
      expect(q.validationNote?.startsWith('lex:')).toBeFalsy();
      expect(q.verificationStatus).toBe('VERIFIED');
      expect(Array.isArray(q.sources) && q.sources.length > 0).toBe(true);
      expect(q.answers.length).toBeGreaterThanOrEqual(8);
      expect(q.promptAr).not.toMatch(/USA|عمادة|كرسي لقبي|كرة القدم الأمريكية/);

      const norm = normalizeText(q.promptAr);
      expect(seenPrompts.has(norm)).toBe(false);
      seenPrompts.add(norm);
    }

    const report = JSON.parse(fs.readFileSync(reportPath, 'utf-8'));
    expect(report.verifiedQuestionsCount).toBe(questions.length);
    expect(report.missingSourceCount).toBe(0);
  });

  it('enforces balanced worldwide regional distribution with zero concentration flags', () => {
    const geo = JSON.parse(fs.readFileSync(geoReportPath, 'utf-8'));
    expect(geo.flaggedCategoriesCount).toBe(0);

    const reg = geo.regionalDistribution;
    expect(reg['Africa'].actualSharePct).toBeGreaterThanOrEqual(18.0);
    expect(reg['Africa'].actualSharePct).toBeLessThanOrEqual(22.0);
    expect(reg['Asia'].actualSharePct).toBeGreaterThanOrEqual(18.0);
    expect(reg['Asia'].actualSharePct).toBeLessThanOrEqual(22.0);
    expect(reg['Europe'].actualSharePct).toBeGreaterThanOrEqual(18.0);
    expect(reg['Europe'].actualSharePct).toBeLessThanOrEqual(22.0);
    expect(reg['North America'].actualSharePct).toBeGreaterThanOrEqual(10.0);
    expect(reg['North America'].actualSharePct).toBeLessThanOrEqual(14.0);
    expect(reg['South America'].actualSharePct).toBeGreaterThanOrEqual(10.0);
    expect(reg['South America'].actualSharePct).toBeLessThanOrEqual(14.0);
    expect(reg['Middle East & Arab World'].actualSharePct).toBeGreaterThanOrEqual(8.5);
    expect(reg['Middle East & Arab World'].actualSharePct).toBeLessThanOrEqual(11.5);
    expect(reg['Oceania'].actualSharePct).toBeGreaterThanOrEqual(5.0);
    expect(reg['Oceania'].actualSharePct).toBeLessThanOrEqual(7.5);
  });
});
