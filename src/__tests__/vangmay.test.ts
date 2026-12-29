/*
 * Shriradhakrishnasharnam Informatics — Shriradhakrishna Software Ecosystem
 * Copyright (C) 2026 Shriradhakrishnasharnam Informatics
 * Founder: B. R. Shriradhakrishnasharnam
 * SPDX-License-Identifier: AGPL-3.0-or-later
 */

import { describe, expect, it } from 'vitest';
import {
  VANGMAY_JSDELIVR_BASE,
  VANGMAY_RAW_BASE,
  VANGMAY_REFERENCE_FILES,
  VANGMAY_STOTRA_FILES,
  VANGMAY_TEXT_FILES,
} from '../services/corpusLoader';

describe('shriradhakrishna-sanskrit-vangmay integration manifest', () => {
  it('binds primary CDN and raw URLs to shriradhakrishna-sanskrit-vangmay', () => {
    expect(VANGMAY_JSDELIVR_BASE).toContain('shriradhakrishna-sanskrit-vangmay');
    expect(VANGMAY_RAW_BASE).toContain('shriradhakrishna-sanskrit-vangmay');
  });

  it('registers all 13 reference files (ashtadhyayi, chhanda, dhatu, amarakosha, apte 0-2, mw 0-5)', () => {
    expect(VANGMAY_REFERENCE_FILES.length).toBe(13);
    const ids = new Set(VANGMAY_REFERENCE_FILES.map((f) => f.id));
    expect(ids.has('ref_ashtadhyayi')).toBe(true);
    expect(ids.has('ref_chhanda')).toBe(true);
    expect(ids.has('ref_dhatu')).toBe(true);
    expect(ids.has('ref_kosha_amara')).toBe(true);
    expect(ids.has('ref_kosha_apte0')).toBe(true);
    expect(ids.has('ref_kosha_apte2')).toBe(true);
    expect(ids.has('ref_kosha_mw0')).toBe(true);
    expect(ids.has('ref_kosha_mw5')).toBe(true);
  });

  it('registers adhyatma-shastra stotra sangrah parts 1 & 2', () => {
    expect(VANGMAY_STOTRA_FILES.length).toBe(2);
    expect(VANGMAY_STOTRA_FILES[0].path).toBe('adhyatma-shastra/shriradhakrishna-stotra-sangrah-part1.json');
    expect(VANGMAY_STOTRA_FILES[1].path).toBe('adhyatma-shastra/shriradhakrishna-stotra-sangrah-part2.json');
  });

  it('registers all 7 Valmiki Ramayana moolam Kandas', () => {
    expect(VANGMAY_TEXT_FILES.length).toBe(7);
    expect(VANGMAY_TEXT_FILES[0].path).toContain('1-BalaKandam-mulam.txt');
    expect(VANGMAY_TEXT_FILES[6].path).toContain('7-UttaraKandam-mulam.txt');
  });
});
