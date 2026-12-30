/*
 * Shriradhakrishnasharnam Informatics — Shriradhakrishna Software Ecosystem
 * Copyright (C) 2026 Shriradhakrishnasharnam Informatics
 * Founder: B. R. Shriradhakrishnasharnam
 * SPDX-License-Identifier: AGPL-3.0-or-later
 */

import { describe, expect, it } from 'vitest';
import fs from 'node:fs';
import path from 'node:path';
import { scoreSectionedExam } from '../utils/scoring';
import { hasMathDelimiters, renderLatexToHtml, splitMathSegments } from '../components/MathText';
import { filterMnemonics } from '../pages/MnemonicVaultPage';
import type { ExamSectionBlueprint, Question, SubjectManifest, SubjectMnemonic } from '../types/models';

const makeQ = (id: string, domain: string, correctIndex: number): Question => ({
  id,
  subject: 'physics',
  track: ['csir-net-physics'],
  domain,
  difficulty: 2,
  type: 'mcq',
  stem: `Test question ${id}`,
  options: ['Opt A', 'Opt B', 'Opt C', 'Opt D'],
  correct_index: correctIndex,
  explanation: 'Derivation explanation.',
  mnemonic: 'Memory hook.',
  citation: { work_title: 'Griffiths', locus: 'Ch. 1' },
  source_kind: 'original',
  license: 'original-shriradhakrishna-agplv3',
});

describe('scoreSectionedExam (CSIR-UGC NET & UGC NET Code 87 attempt caps)', () => {
  it('enforces exact CSIR-NET Physics per-part attempt caps and ignores over-attempted items', () => {
    const bpA: ExamSectionBlueprint = { name: 'Part A', totalQuestions: 3, maxAttempt: 2, marksPerCorrect: 2, negativePenalty: 0.5 };
    const bpB: ExamSectionBlueprint = { name: 'Part B', totalQuestions: 3, maxAttempt: 2, marksPerCorrect: 3.5, negativePenalty: 0.875 };
    const bpC: ExamSectionBlueprint = { name: 'Part C', totalQuestions: 3, maxAttempt: 2, marksPerCorrect: 5, negativePenalty: 1.25 };

    const qsA = [makeQ('a1', 'apt', 0), makeQ('a2', 'apt', 1), makeQ('a3', 'apt', 2)];
    const qsB = [makeQ('b1', 'qm', 0), makeQ('b2', 'qm', 1), makeQ('b3', 'qm', 2)];
    const qsC = [makeQ('c1', 'em', 0), makeQ('c2', 'em', 1), makeQ('c3', 'em', 2)];

    // Over-attempt all 3 in Part A (first 2 evaluated: a1 correct, a2 wrong; a3 ignored)
    const answers: Record<string, number> = {
      a1: 0, a2: 0, a3: 2,
      b1: 0, b2: 1,
      c1: 0, c2: 2, c3: 2, // c3 ignored even though correct
    };

    const res = scoreSectionedExam(
      [
        { blueprint: bpA, questions: qsA },
        { blueprint: bpB, questions: qsB },
        { blueprint: bpC, questions: qsC },
      ],
      answers,
      { title: 'CSIR Physics Test', preset: 'csir-physics-full', timeSec: 600, applyNegative: true },
    );

    expect(res.sections[0].ignoredOverCap).toBe(1);
    expect(res.sections[0].score).toBe(1.5); // +2 - 0.5
    expect(res.sections[1].score).toBe(7); // +3.5 + 3.5
    expect(res.sections[2].ignoredOverCap).toBe(1);
    expect(res.sections[2].score).toBe(3.75); // +5 - 1.25
    expect(res.score).toBe(12.25);
    expect(res.maxScore).toBe(21); // 2*2 + 2*3.5 + 2*5
    expect(res.wrongIds).toEqual(['a2', 'c2']);
  });

  it('supports UGC NET Code 87 zero negative marking and Botany +4 / -1.0 Part C', () => {
    const p1: ExamSectionBlueprint = { name: 'Paper 1', totalQuestions: 2, maxAttempt: 2, marksPerCorrect: 2, negativePenalty: 0.5 };
    const p2: ExamSectionBlueprint = { name: 'Paper 2', totalQuestions: 2, maxAttempt: 2, marksPerCorrect: 4, negativePenalty: 1.0 };
    const qs1 = [makeQ('p1a', 'cs', 0), makeQ('p1b', 'cs', 1)];
    const qs2 = [makeQ('p2a', 'bot', 0), makeQ('p2b', 'bot', 1)];

    const zeroNeg = scoreSectionedExam(
      [{ blueprint: p1, questions: qs1 }, { blueprint: p2, questions: qs2 }],
      { p1a: 0, p1b: 0, p2a: 0, p2b: 0 },
      { title: 'Code 87 Zero Neg', preset: 'ugc-cs-full', timeSec: 120, applyNegative: false },
    );
    expect(zeroNeg.score).toBe(6);

    const withNeg = scoreSectionedExam(
      [{ blueprint: p1, questions: qs1 }, { blueprint: p2, questions: qs2 }],
      { p1a: 0, p1b: 0, p2a: 0, p2b: 0 },
      { title: 'With Neg', preset: 'ugc-cs-full', timeSec: 120, applyNegative: true },
    );
    expect(withNeg.score).toBe(4.5); // (2 - 0.5) + (4 - 1.0)
  });
});

describe('Offline KaTeX MathText utilities', () => {
  it('splits inline, display, and escaped dollar segments safely', () => {
    const segs = splitMathSegments('Price is \\$5 while $\\hat{H}\\psi = E\\psi$ and $$\\nabla \\times \\mathbf{E} = -\\partial \\mathbf{B}/\\partial t$$.');
    expect(segs.some((s) => s.kind === 'inline' && s.value.includes('\\hat{H}'))).toBe(true);
    expect(segs.some((s) => s.kind === 'display' && s.value.includes('\\nabla'))).toBe(true);
    expect(segs[0].value).toContain('$5');
    expect(hasMathDelimiters('Plain text without math')).toBe(false);
    expect(hasMathDelimiters('Wave $E=hf$')).toBe(true);
  });

  it('renders LaTeX to HTML offline with KaTeX without throwing', () => {
    const html = renderLatexToHtml('\\frac{1}{2}m v^2', false);
    expect(html).toContain('katex');
    expect(html).toContain('mfrac');
  });
});

describe('Mnemonic Vault filtering', () => {
  const sample: SubjectMnemonic[] = [
    { id: 'm1', subject: 'physics', unit: 'U05 Thermo', title: 'Maxwell Square', hook: 'Good Physicists Have Studied', expansion: 'G, P, H, S, U, V, F, T', exam_tip: 'Arrows give sign' },
    { id: 'm2', subject: 'botany', unit: 'U04 Physiology', title: 'Essential Nutrients', hook: 'C. HOPKNS CaFe Mg', expansion: 'Macronutrients', exam_tip: 'Check Ni' },
    { id: 'm3', subject: 'computer-science', unit: 'U09 Networks', title: 'OSI Layers', hook: 'Please Do Not Throw Sausage Pizza Away', expansion: '7 layers', exam_tip: 'Bottom-up' },
  ];

  it('filters mnemonics by discipline, unit, and search query', () => {
    expect(filterMnemonics(sample, 'physics', 'all', '').length).toBe(1);
    expect(filterMnemonics(sample, 'all', 'all', 'sausage').map((x) => x.id)).toEqual(['m3']);
    expect(filterMnemonics(sample, 'botany', 'U04 Physiology', 'cafe').map((x) => x.id)).toEqual(['m2']);
    expect(filterMnemonics(sample, 'physics', 'U09 Networks', '')).toEqual([]);
  });
});

describe('Unit-sharded offline subject packs on disk', () => {
  const root = path.resolve(process.cwd(), 'public/data/subjects');

  for (const subj of ['physics', 'botany', 'computer-science'] as const) {
    it(`has valid manifest, 5,000 Qs, >=150 mnemonics, and 4 cheat sheets for ${subj}`, () => {
      const dir = path.join(root, subj);
      const manifest = JSON.parse(fs.readFileSync(path.join(dir, 'manifest.json'), 'utf8')) as SubjectManifest;
      expect(manifest.subject).toBe(subj);
      expect(manifest.total_questions).toBe(5000);
      expect(manifest.license).toBe('original-shriradhakrishna-agplv3');
      expect(manifest.mnemonics_count).toBeGreaterThanOrEqual(150);
      expect(manifest.cheatsheets_count).toBe(4);
      const sumQs = manifest.units.reduce((s, u) => s + u.question_count, 0);
      expect(sumQs).toBe(5000);
      for (const u of manifest.units) {
        expect(fs.existsSync(path.join(dir, u.file))).toBe(true);
      }
      expect(fs.existsSync(path.join(dir, 'study-guides.json'))).toBe(true);
      expect(fs.existsSync(path.join(dir, 'mnemonics.json'))).toBe(true);
      expect(fs.existsSync(path.join(dir, 'cheatsheets.json'))).toBe(true);
    });
  }
});
