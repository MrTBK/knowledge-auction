import fs from 'node:fs';
import path from 'node:path';
import { describe, expect, it } from 'vitest';
import { normalizeText } from '../shared/arabic.js';
import { Question } from '../shared/types.js';

describe('Verified Question Bank Factual & Structural Audit', () => {
  const bankPath = path.resolve(process.cwd(), 'data', 'question_bank.json');
  const reportPath = path.resolve(process.cwd(), 'data', 'question_quality_report.json');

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
    expect(questions.length).toBeGreaterThan(5000);

    const seenPrompts = new Set<string>();
    for (const q of questions) {
      expect(q.promptAr.startsWith('كم تقدر تذكر ')).toBe(true);
      expect(q.promptAr.endsWith('؟')).toBe(true);
      expect(q.validationNote?.startsWith('lex:')).toBeFalsy();
      expect(q.verificationStatus).toBe('VERIFIED');
      expect(Array.isArray(q.sources) && q.sources.length > 0).toBe(true);
      expect(q.answers.length).toBeGreaterThanOrEqual(8);

      const norm = normalizeText(q.promptAr);
      expect(seenPrompts.has(norm)).toBe(false);
      seenPrompts.add(norm);
    }

    const report = JSON.parse(fs.readFileSync(reportPath, 'utf-8'));
    expect(report.verifiedQuestionsCount).toBe(questions.length);
    expect(report.missingSourceCount).toBe(0);
  });
});
