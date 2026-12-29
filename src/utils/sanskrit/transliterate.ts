/*
 * Shriradhakrishnasharnam Informatics — Shriradhakrishna Software Ecosystem
 * Copyright (C) 2026 Shriradhakrishnasharnam Informatics
 * Founder: B. R. Shriradhakrishnasharnam
 * SPDX-License-Identifier: AGPL-3.0-or-later
 */

import type { ScriptType } from '../../types/models';

export interface TranslitOptions {
  stripVedic?: boolean;
}

// Canonical token table anchored on SLP1 as the lossless internal pivot
const VOWELS: Array<{ deva: string; matra: string; slp1: string; iast: string; iso: string; itrans: string }> = [
  { deva: 'अ', matra: '', slp1: 'a', iast: 'a', iso: 'a', itrans: 'a' },
  { deva: 'आ', matra: 'ा', slp1: 'A', iast: 'ā', iso: 'ā', itrans: 'A' },
  { deva: 'इ', matra: 'ि', slp1: 'i', iast: 'i', iso: 'i', itrans: 'i' },
  { deva: 'ई', matra: 'ी', slp1: 'I', iast: 'ī', iso: 'ī', itrans: 'I' },
  { deva: 'उ', matra: 'ु', slp1: 'u', iast: 'u', iso: 'u', itrans: 'u' },
  { deva: 'ऊ', matra: 'ू', slp1: 'U', iast: 'ū', iso: 'ū', itrans: 'U' },
  { deva: 'ॠ', matra: 'ॄ', slp1: 'F', iast: 'ṝ', iso: 'r̥̄', itrans: 'RRi' },
  { deva: 'ऋ', matra: 'ृ', slp1: 'f', iast: 'ṛ', iso: 'r̥', itrans: 'R^i' },
  { deva: 'ॡ', matra: 'ॣ', slp1: 'X', iast: 'ḹ', iso: 'l̥̄', itrans: 'LLi' },
  { deva: 'ऌ', matra: 'ॢ', slp1: 'x', iast: 'ḷ', iso: 'l̥', itrans: 'L^i' },
  { deva: 'ऐ', matra: 'ै', slp1: 'E', iast: 'ai', iso: 'ai', itrans: 'ai' },
  { deva: 'ए', matra: 'े', slp1: 'e', iast: 'e', iso: 'ē', itrans: 'e' },
  { deva: 'औ', matra: 'ौ', slp1: 'O', iast: 'au', iso: 'au', itrans: 'au' },
  { deva: 'ओ', matra: 'ो', slp1: 'o', iast: 'o', iso: 'ō', itrans: 'o' },
];

const CONSONANTS: Array<{ deva: string; slp1: string; iast: string; iso: string; itrans: string }> = [
  { deva: 'ख', slp1: 'K', iast: 'kh', iso: 'kh', itrans: 'kh' },
  { deva: 'घ', slp1: 'G', iast: 'gh', iso: 'gh', itrans: 'gh' },
  { deva: 'छ', slp1: 'C', iast: 'ch', iso: 'ch', itrans: 'chh' },
  { deva: 'झ', slp1: 'J', iast: 'jh', iso: 'jh', itrans: 'jh' },
  { deva: 'ठ', slp1: 'W', iast: 'ṭh', iso: 'ṭh', itrans: 'Th' },
  { deva: 'ढ', slp1: 'Q', iast: 'ḍh', iso: 'ḍh', itrans: 'Dh' },
  { deva: 'थ', slp1: 'T', iast: 'th', iso: 'th', itrans: 'th' },
  { deva: 'ध', slp1: 'D', iast: 'dh', iso: 'dh', itrans: 'dh' },
  { deva: 'फ', slp1: 'P', iast: 'ph', iso: 'ph', itrans: 'ph' },
  { deva: 'भ', slp1: 'B', iast: 'bh', iso: 'bh', itrans: 'bh' },
  { deva: 'क', slp1: 'k', iast: 'k', iso: 'k', itrans: 'k' },
  { deva: 'ग', slp1: 'g', iast: 'g', iso: 'g', itrans: 'g' },
  { deva: 'ङ', slp1: 'N', iast: 'ṅ', iso: 'ṅ', itrans: '~N' },
  { deva: 'च', slp1: 'c', iast: 'c', iso: 'c', itrans: 'ch' },
  { deva: 'ज', slp1: 'j', iast: 'j', iso: 'j', itrans: 'j' },
  { deva: 'ञ', slp1: 'Y', iast: 'ñ', iso: 'ñ', itrans: '~n' },
  { deva: 'ट', slp1: 'w', iast: 'ṭ', iso: 'ṭ', itrans: 'T' },
  { deva: 'ड', slp1: 'q', iast: 'ḍ', iso: 'ḍ', itrans: 'D' },
  { deva: 'ण', slp1: 'R', iast: 'ṇ', iso: 'ṇ', itrans: 'N' },
  { deva: 'त', slp1: 't', iast: 't', iso: 't', itrans: 't' },
  { deva: 'द', slp1: 'd', iast: 'd', iso: 'd', itrans: 'd' },
  { deva: 'न', slp1: 'n', iast: 'n', iso: 'n', itrans: 'n' },
  { deva: 'प', slp1: 'p', iast: 'p', iso: 'p', itrans: 'p' },
  { deva: 'ब', slp1: 'b', iast: 'b', iso: 'b', itrans: 'b' },
  { deva: 'म', slp1: 'm', iast: 'm', iso: 'm', itrans: 'm' },
  { deva: 'य', slp1: 'y', iast: 'y', iso: 'y', itrans: 'y' },
  { deva: 'र', slp1: 'r', iast: 'r', iso: 'r', itrans: 'r' },
  { deva: 'ल', slp1: 'l', iast: 'l', iso: 'l', itrans: 'l' },
  { deva: 'ळ', slp1: 'L', iast: 'ḷ', iso: 'ḷ', itrans: 'L' },
  { deva: 'व', slp1: 'v', iast: 'v', iso: 'v', itrans: 'v' },
  { deva: 'श', slp1: 'S', iast: 'ś', iso: 'ś', itrans: 'sh' },
  { deva: 'ष', slp1: 'z', iast: 'ṣ', iso: 'ṣ', itrans: 'Sh' },
  { deva: 'स', slp1: 's', iast: 's', iso: 's', itrans: 's' },
  { deva: 'ह', slp1: 'h', iast: 'h', iso: 'h', itrans: 'h' },
];

const MARKS: Array<{ deva: string; slp1: string; iast: string; iso: string; itrans: string }> = [
  { deva: 'ं', slp1: 'M', iast: 'ṃ', iso: 'ṁ', itrans: 'M' },
  { deva: 'ँ', slp1: '~', iast: 'm̐', iso: 'm̐', itrans: '.N' },
  { deva: 'ः', slp1: 'H', iast: 'ḥ', iso: 'ḥ', itrans: 'H' },
  { deva: 'ऽ', slp1: "'", iast: "'", iso: '’', itrans: '.a' },
  { deva: '॥', slp1: '||', iast: '॥', iso: '॥', itrans: '||' },
  { deva: '।', slp1: '|', iast: '।', iso: '।', itrans: '|' },
  { deva: 'ॐ', slp1: 'oM', iast: 'oṃ', iso: 'ōṁ', itrans: 'OM' },
];

const VIRAMA = '्';
const DEVA_DIGITS = '०१२३४५६७८९';
const VEDIC_MARKS = /[\u0951-\u0954\u1CD0-\u1CFF\uA8E0-\uA8F1]/g;

const vByDeva = new Map(VOWELS.map((v) => [v.deva, v]));
const vByMatra = new Map(VOWELS.filter((v) => v.matra).map((v) => [v.matra, v]));
const vBySlp = new Map(VOWELS.map((v) => [v.slp1, v]));
const cByDeva = new Map(CONSONANTS.map((c) => [c.deva, c]));
const cBySlp = new Map(CONSONANTS.map((c) => [c.slp1, c]));
const mByDeva = new Map(MARKS.map((m) => [m.deva, m]));
const mBySlp = new Map(MARKS.map((m) => [m.slp1, m]));

function devaToSlp1(input: string, stripVedic: boolean): string {
  const s = stripVedic ? input.normalize('NFC').replace(VEDIC_MARKS, '') : input.normalize('NFC');
  let out = '';
  for (let i = 0; i < s.length; i++) {
    const ch = s[i];
    const cons = cByDeva.get(ch);
    if (cons) {
      out += cons.slp1;
      const next = s[i + 1];
      if (next === VIRAMA) {
        i++;
      } else if (next && vByMatra.has(next)) {
        out += vByMatra.get(next)!.slp1;
        i++;
      } else {
        out += 'a';
      }
      continue;
    }
    const vow = vByDeva.get(ch);
    if (vow) {
      out += vow.slp1;
      continue;
    }
    const mark = mByDeva.get(ch);
    if (mark) {
      out += mark.slp1;
      continue;
    }
    const digIdx = DEVA_DIGITS.indexOf(ch);
    if (digIdx >= 0) {
      out += String(digIdx);
      continue;
    }
    if (ch === VIRAMA) continue;
    out += ch;
  }
  return out;
}

function slp1ToDeva(input: string): string {
  let out = '';
  for (let i = 0; i < input.length; i++) {
    const two = input.slice(i, i + 2);
    if (two === '||') {
      out += '॥';
      i++;
      continue;
    }
    const ch = input[i];
    const cons = cBySlp.get(ch);
    if (cons) {
      out += cons.deva;
      const next = input[i + 1];
      if (next && vBySlp.has(next)) {
        out += vBySlp.get(next)!.matra;
        i++;
      } else {
        out += VIRAMA;
      }
      continue;
    }
    const vow = vBySlp.get(ch);
    if (vow) {
      out += vow.deva;
      continue;
    }
    const mark = mBySlp.get(ch);
    if (mark) {
      out += mark.deva;
      continue;
    }
    out += ch;
  }
  return out;
}

function romanToSlp1(input: string, from: 'iast' | 'iso15919' | 'itrans'): string {
  const key = from === 'iso15919' ? 'iso' : from;
  const pairs: Array<[string, string]> = [];
  for (const m of MARKS) pairs.push([m[key], m.slp1]);
  for (const c of CONSONANTS) pairs.push([c[key], c.slp1]);
  for (const v of VOWELS) pairs.push([v[key], v.slp1]);
  if (from === 'itrans') {
    pairs.push(['aa', 'A'], ['ii', 'I'], ['uu', 'U'], ['R^I', 'F'], ['L^I', 'X'], ['Ch', 'C'], ['shh', 'z'], ['w', 'v']);
  }
  pairs.sort((a, b) => b[0].length - a[0].length);

  let out = '';
  let i = 0;
  while (i < input.length) {
    let matched = false;
    for (const [src, dst] of pairs) {
      if (src && input.startsWith(src, i)) {
        out += dst;
        i += src.length;
        matched = true;
        break;
      }
    }
    if (!matched) {
      out += input[i];
      i++;
    }
  }
  return out;
}

function slp1ToRoman(input: string, to: 'iast' | 'iso15919' | 'itrans'): string {
  const key = to === 'iso15919' ? 'iso' : to;
  let out = '';
  for (let i = 0; i < input.length; i++) {
    const two = input.slice(i, i + 2);
    if (two === '||') {
      out += mBySlp.get('||')![key];
      i++;
      continue;
    }
    const ch = input[i];
    if (cBySlp.has(ch)) {
      out += cBySlp.get(ch)![key];
    } else if (vBySlp.has(ch)) {
      out += vBySlp.get(ch)![key];
    } else if (mBySlp.has(ch)) {
      out += mBySlp.get(ch)![key];
    } else {
      out += ch;
    }
  }
  return out;
}

export function transliterate(
  input: string,
  from: ScriptType,
  to: ScriptType,
  opts: TranslitOptions = {},
): string {
  if (!input || from === to) {
    return opts.stripVedic && from === 'devanagari'
      ? input.normalize('NFC').replace(VEDIC_MARKS, '')
      : input;
  }
  const stripVedic = opts.stripVedic ?? false;
  let slp = '';
  if (from === 'devanagari') slp = devaToSlp1(input, stripVedic);
  else if (from === 'slp1') slp = input;
  else slp = romanToSlp1(input, from);

  if (to === 'slp1') return slp;
  if (to === 'devanagari') return slp1ToDeva(slp);
  return slp1ToRoman(slp, to);
}

/**
 * Convenience helper to render Devanagari source text into the user's selected script.
 */
export function renderScript(textDeva: string, target: ScriptType, stripVedic = false): string {
  return transliterate(textDeva, 'devanagari', target, { stripVedic });
}
