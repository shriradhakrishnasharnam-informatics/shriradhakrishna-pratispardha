/*
 * Shriradhakrishnasharnam Informatics — Shriradhakrishna Software Ecosystem
 * Copyright (C) 2026 Shriradhakrishnasharnam Informatics
 * Founder: B. R. Shriradhakrishnasharnam
 * SPDX-License-Identifier: AGPL-3.0-or-later
 */

import { transliterate } from './transliterate';

const VEDIC_ACCENTS_RX = /[\u0951-\u0954\u1CD0-\u1CFF\uA8E0-\uA8F1]/g;
const DANDAS_PUNCT_RX = /[।॥,.;:!?'"“”‘’()[\]{}\-—–_*/\\+=|~`@#$%^&<>0-9०-९]/g;

/**
 * Strips Vedic pitch/svara accents from Devanagari or extended text.
 */
export function stripVedicAccents(input: string): string {
  return (input || '').normalize('NFC').replace(VEDIC_ACCENTS_RX, '');
}

/**
 * Canonical Sanskrit fuzzy normalization across Devanagari & Roman transliteration:
 * - Normalizes NFC, removes zero-width joiners/non-joiners, nukta, dandas & Vedic accents
 * - Folds anusvāra (ं / ṃ / ṁ), candrabindu (ँ), and homorganic nasals before stops
 * - Folds final म् -> ं so 'shrimadbhagavat', 'śrīmadbhāgavata', and 'श्रीमद्भागवत' match identically
 */
export function normalizeSanskrit(input: string): string {
  if (!input) return '';
  let s = input.normalize('NFC');
  s = s.replace(/[\u200B-\u200D\uFEFF]/g, '');
  s = stripVedicAccents(s);
  s = s.replace(/\u093C/g, ''); // nukta
  s = s.replace(/ऽ/g, ''); // avagraha

  // Convert Devanagari to IAST-like simplified phonetic key for cross-script matching
  if (/[\u0900-\u097F]/.test(s)) {
    s = transliterate(s, 'devanagari', 'iast', { stripVedic: true });
  }

  s = s
    .toLowerCase()
    .replace(/ā/g, 'a')
    .replace(/ī/g, 'i')
    .replace(/ū/g, 'u')
    .replace(/[ṛṝ]/g, 'r')
    .replace(/[ḷḹ]/g, 'l')
    .replace(/[ṅñṇ]/g, 'n')
    .replace(/ṭ/g, 't')
    .replace(/ḍ/g, 'd')
    .replace(/[śṣ]/g, 'sh')
    .replace(/[ṃṁ]/g, 'm')
    .replace(/ḥ/g, 'h')
    .replace(/['’]/g, '');

  // Fold common final-a / schwa variation and whitespace
  s = s.replace(DANDAS_PUNCT_RX, ' ');
  s = s.replace(/\s+/g, '');
  // Normalize final nasals m/n variants
  s = s.replace(/n([kgcjtdpb])/g, 'm$1');
  s = s.replace(/([kgcjtdpbyrlvwsh])a$/g, '$1');
  return s;
}

export function sanskritIncludes(haystack: string, needle: string): boolean {
  const n = normalizeSanskrit(needle);
  if (!n) return true;
  return normalizeSanskrit(haystack).includes(n);
}
