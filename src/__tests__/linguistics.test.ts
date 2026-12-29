/*
 * Shriradhakrishnasharnam Informatics — Shriradhakrishna Software Ecosystem
 * Copyright (C) 2026 Shriradhakrishnasharnam Informatics
 * Founder: B. R. Shriradhakrishnasharnam
 * SPDX-License-Identifier: AGPL-3.0-or-later
 */

import { describe, expect, it } from 'vitest';
import { readFileSync, readdirSync } from 'node:fs';
import { join } from 'node:path';
import { normalizeSanskrit, sanskritIncludes, stripVedicAccents } from '../utils/sanskrit/normalizeSanskrit';
import { transliterate } from '../utils/sanskrit/transliterate';
import { phoneticToDevanagari } from '../utils/sanskrit/phoneticInput';
import { detectVerseMeterBadge, scanPada } from '../utils/sanskrit/chandas';
import { joinSandhi } from '../utils/sanskrit/sandhi';
import { createSRSCard, reviewSM2 } from '../utils/sm2';
import { scoreExam } from '../utils/scoring';
import type { Question } from '../types/models';

describe('Sanskrit fuzzy normalization', () => {
  it('matches Devanāgarī, IAST, and ASCII forms identically', () => {
    const a = normalizeSanskrit('श्रीमद्भागवत');
    const b = normalizeSanskrit('śrīmadbhāgavata');
    const c = normalizeSanskrit('shrimadbhagavat');
    expect(a).toBe(b);
    expect(b).toBe(c);
    expect(sanskritIncludes('श्रीमद्भगवद्गीता', 'bhagavadgita')).toBe(true);
  });

  it('strips Vedic svara pitch accents cleanly', () => {
    expect(stripVedicAccents('अग्नि॒मीळे॑ पु॒रोहि॑तं')).toBe('अग्निमीळे पुरोहितं');
  });
});

describe('5-script transliteration round-trips', () => {
  const sample = 'धर्मक्षेत्रे कुरुक्षेत्रे';

  it('round-trips Devanāgarī ↔ IAST ↔ SLP1 ↔ Devanāgarī', () => {
    const iast = transliterate(sample, 'devanagari', 'iast');
    expect(iast).toContain('dharmakṣetre');
    expect(transliterate(iast, 'iast', 'devanagari')).toBe(sample);

    const slp = transliterate(sample, 'devanagari', 'slp1');
    expect(transliterate(slp, 'slp1', 'devanagari')).toBe(sample);
  });

  it('converts Devanāgarī to ISO-15919 and ITRANS', () => {
    const iso = transliterate('योगः', 'devanagari', 'iso15919');
    expect(iso).toContain('yōgaḥ');
    const itrans = transliterate('विद्या', 'devanagari', 'itrans');
    expect(transliterate(itrans, 'itrans', 'devanagari')).toBe('विद्या');
  });
});

describe('Phonetic Sanskrit typing engine', () => {
  it('converts ITRANS, Harvard-Kyoto, and IAST-phonetic inputs', () => {
    expect(phoneticToDevanagari('namaste', 'itrans')).toBe('नमस्ते');
    expect(phoneticToDevanagari('sUrya', 'hk')).toBe('सूर्य');
    expect(phoneticToDevanagari('śāstra', 'iast-phonetic')).toBe('शास्त्र');
    expect(phoneticToDevanagari('राधा', 'native')).toBe('राधा');
  });
});

describe('Chandas Laghu-Guru scansion', () => {
  it('detects Mandākrāntā (17 akṣaras) and Anuṣṭubh (8 akṣaras)', () => {
    const mRes = scanPada('कश्चित्कान्ताविरहगुरुणा स्वाधिकारात्प्रमत्तः', true);
    expect(mRes.aksharas).toBe(17);
    expect(mRes.matchedMeters.some((m) => m.name === 'मन्दाक्रान्ता')).toBe(true);

    const badge = detectVerseMeterBadge('धर्मक्षेत्रे कुरुक्षेत्रे समवेता युयुत्सवः');
    expect(badge).toBe('अनुष्टुप्');
  });
});

describe('Sandhi joiner', () => {
  it('applies exact Ac, Hal & Visarga rules with sūtra numbers', () => {
    expect(joinSandhi('विद्या', 'आलयः').joined).toBe('विद्यालयः');
    expect(joinSandhi('विद्या', 'आलयः').sutra).toBe('6.1.101');
    expect(joinSandhi('सूर्य', 'उदयः').joined).toBe('सूर्योदयः');
    expect(joinSandhi('नमः', 'ते').joined).toBe('नमस्ते');
    expect(joinSandhi('वाक्', 'ईशः').joined).toBe('वागीशः');
  });
});

describe('SM-2 spaced-repetition scheduler', () => {
  it('advances intervals on Good/Easy and resets on lapse', () => {
    const now = 1_700_000_000_000;
    const c0 = createSRSCard('c1', 'kanthapatha', 'front', 'back');
    const c1 = reviewSM2(c0, 4, now);
    expect(c1.repetition).toBe(1);
    expect(c1.interval).toBe(1);

    const c2 = reviewSM2(c1, 4, now);
    expect(c2.repetition).toBe(2);
    expect(c2.interval).toBe(6);

    const c3 = reviewSM2(c2, 1, now);
    expect(c3.repetition).toBe(0);
    expect(c3.interval).toBe(1);
  });
});

describe('CBT scoring & negative marking', () => {
  const qs: Question[] = [
    {
      id: 'q1', track: ['net-73'], domain: 'vyakarana', difficulty: 1, type: 'mcq',
      stem: 'S1', options: ['a', 'b', 'c', 'd'], correct_index: 0,
      explanation: 'E1', citation: { work_title: 'Aṣṭādhyāyī', locus: '1.1.1' },
      source_kind: 'original', license: 'original-shriradhakrishna-agplv3',
    },
    {
      id: 'q2', track: ['net-73'], domain: 'darshana', difficulty: 1, type: 'mcq',
      stem: 'S2', options: ['a', 'b', 'c', 'd'], correct_index: 1,
      explanation: 'E2', citation: { work_title: 'Sāṅkhya', locus: '1' },
      source_kind: 'original', license: 'original-shriradhakrishna-agplv3',
    },
  ];

  it('computes net scores accurately with and without negative marking', () => {
    const noNeg = scoreExam(qs, { q1: 0, q2: 3 }, { marksPerCorrect: 2, negativeMark: 0 });
    expect(noNeg.score).toBe(2);
    expect(noNeg.correct).toBe(1);
    expect(noNeg.wrong).toBe(1);

    const neg = scoreExam(qs, { q1: 0, q2: 3 }, { marksPerCorrect: 2, negativeMark: 0.25 });
    expect(neg.score).toBe(1.5);
    expect(neg.wrongIds).toEqual(['q2']);
  });
});

describe('Bundled public/data JSON packs integrity', () => {
  const dataDir = join(process.cwd(), 'public', 'data');
  const files = readdirSync(dataDir).filter((f) => f.endsWith('.json'));
  const allowedLicenses = new Set(['public-domain', 'CC0-1.0', 'CC-BY-4.0', 'original-shriradhakrishna-agplv3']);

  it('every JSON pack parses cleanly and declares an approved license', () => {
    expect(files.length).toBeGreaterThanOrEqual(16);
    for (const file of files) {
      const parsed = JSON.parse(readFileSync(join(dataDir, file), 'utf-8')) as { license?: string };
      expect(allowedLicenses.has(parsed.license ?? ''), `Invalid license in ${file}: ${parsed.license}`).toBe(true);
    }
  });
});
