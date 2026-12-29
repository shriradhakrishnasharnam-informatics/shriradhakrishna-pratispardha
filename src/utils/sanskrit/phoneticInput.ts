/*
 * Shriradhakrishnasharnam Informatics — Shriradhakrishna Software Ecosystem
 * Copyright (C) 2026 Shriradhakrishnasharnam Informatics
 * Founder: B. R. Shriradhakrishnasharnam
 * SPDX-License-Identifier: AGPL-3.0-or-later
 */

import type { PhoneticScheme } from '../../types/models';
import { transliterate } from './transliterate';

const HK_TO_SLP1_PAIRS: Array<[string, string]> = [
  ['kh', 'K'], ['gh', 'G'], ['ch', 'C'], ['jh', 'J'],
  ['Th', 'W'], ['Dh', 'Q'], ['th', 'T'], ['dh', 'D'],
  ['ph', 'P'], ['bh', 'B'], ['RR', 'F'], ['lR', 'x'],
  ['ai', 'E'], ['au', 'O'], ['||', '||'], ['|', '|'],
  ['A', 'A'], ['I', 'I'], ['U', 'U'], ['R', 'f'],
  ['G', 'N'], ['J', 'Y'], ['T', 'w'], ['D', 'q'],
  ['N', 'R'], ['z', 'S'], ['S', 'z'], ['M', 'M'],
  ['H', 'H'], ["'", "'"],
];

export function phoneticToDevanagari(input: string, scheme: PhoneticScheme): string {
  if (!input || scheme === 'native') return input;
  if (scheme === 'itrans') {
    return transliterate(input, 'itrans', 'devanagari');
  }
  if (scheme === 'iast-phonetic') {
    return transliterate(input, 'iast', 'devanagari');
  }
  // Harvard-Kyoto
  let out = '';
  let i = 0;
  while (i < input.length) {
    let matched = false;
    for (const [hk, slp] of HK_TO_SLP1_PAIRS) {
      if (input.startsWith(hk, i)) {
        out += slp;
        i += hk.length;
        matched = true;
        break;
      }
    }
    if (!matched) {
      out += input[i];
      i++;
    }
  }
  return transliterate(out, 'slp1', 'devanagari');
}

export const PHONETIC_KEYMAP: Record<Exclude<PhoneticScheme, 'native'>, Array<{ key: string; deva: string }>> = {
  itrans: [
    { key: 'a / A (aa)', deva: 'अ / आ' },
    { key: 'i / I (ii)', deva: 'इ / ई' },
    { key: 'u / U (uu)', deva: 'उ / ऊ' },
    { key: 'R^i / RRi', deva: 'ऋ / ॠ' },
    { key: 'k / kh / g / gh / ~N', deva: 'क ख ग घ ङ' },
    { key: 'ch / chh / j / jh / ~n', deva: 'च छ ज झ ञ' },
    { key: 'T / Th / D / Dh / N', deva: 'ट ठ ड ढ ण' },
    { key: 'sh / Sh / s / h', deva: 'श ष स ह' },
    { key: 'M / H / .a / | / ||', deva: 'ं ः ऽ । ॥' },
  ],
  hk: [
    { key: 'a / A / i / I / u / U', deva: 'अ आ इ ई उ ऊ' },
    { key: 'R / RR / lR', deva: 'ऋ ॠ ऌ' },
    { key: 'k kh g gh G', deva: 'क ख ग घ ङ' },
    { key: 'c ch j jh J', deva: 'च छ ज झ ञ' },
    { key: 'T Th D Dh N', deva: 'ट ठ ड ढ ण' },
    { key: 'z / S / s / h', deva: 'श ष स ह' },
    { key: 'M / H / | / ||', deva: 'ं ः । ॥' },
  ],
  'iast-phonetic': [
    { key: 'ā ī ū ṛ ṝ ḷ', deva: 'आ ई ऊ ऋ ॠ ऌ' },
    { key: 'ṅ ñ ṇ ṭ ḍ', deva: 'ङ ञ ण ट ड' },
    { key: 'ś ṣ ṃ ḥ', deva: 'श ष ं ः' },
    { key: '। ॥', deva: '। ॥' },
  ],
};
