/*
 * Shriradhakrishnasharnam Informatics — Shriradhakrishna Software Ecosystem
 * Copyright (C) 2026 Shriradhakrishnasharnam Informatics
 * Founder: B. R. Shriradhakrishnasharnam
 * SPDX-License-Identifier: AGPL-3.0-or-later
 */

import { transliterate } from './transliterate';

export interface Syllable {
  text: string;
  weight: 'L' | 'G';
  reason: string;
}

export interface ScansionResult {
  line: string;
  syllables: Syllable[];
  pattern: string; // e.g. 'LGGLGGLG'
  ganas: string[];
  aksharas: number;
  matras: number;
  matchedMeters: Array<{ name: string; english: string; match: string; lakshan: string }>;
}

const LONG_VOWELS = new Set(['ā', 'ī', 'ū', 'ṝ', 'ḹ', 'e', 'o']);
const DEVA_VOWELS = new Set('अआइईउऊऋॠऌॡएऐओऔ');
const DEVA_MATRAS = new Set('ािीुूृॄॢॣेैोौ');
const DEVA_CONSONANTS = new Set('कखगघङचछजझञटठडढणतथदधनपफबभमयरलळवशषसह');
const VIRAMA = '्';

const GANA_MAP: Record<string, string> = {
  LGG: 'य',
  GGG: 'म',
  GGL: 'त',
  GLG: 'र',
  LGL: 'ज',
  GLL: 'भ',
  LLL: 'न',
  LLG: 'स',
};

export interface KnownMeterPattern {
  name: string;
  english: string;
  aksharas: number;
  pattern: string; // exact or wildcards '.'
  lakshan: string;
}

export const BUILTIN_METERS: KnownMeterPattern[] = [
  { name: 'अनुष्टुप्', english: 'Anuṣṭubh', aksharas: 8, pattern: '....LG..', lakshan: 'श्लोके षष्ठं गुरु ज्ञेयं सर्वत्र लघु पञ्चमम्।' },
  { name: 'इन्द्रवज्रा', english: 'Indravajrā', aksharas: 11, pattern: 'GGLGGLGLGLG', lakshan: 'स्यादिन्द्रवज्रा यदि तौ जगौ गः।' },
  { name: 'उपेन्द्रवज्रा', english: 'Upendravajrā', aksharas: 11, pattern: 'LGLGGLGLGLG', lakshan: 'उपेन्द्रवज्रा जतजास्ततो गौ।' },
  { name: 'उपजातिः', english: 'Upajāti', aksharas: 11, pattern: '.GLGGLGLGLG', lakshan: 'अनन्तरोदीरितलक्ष्मभाजौ पादौ यदीयावुपजातयस्ताः।' },
  { name: 'शालिनी', english: 'Śālinī', aksharas: 11, pattern: 'GGGGGLGGLGG', lakshan: 'मात्तौ गौ चेच्छालिनी वेदलोकैः।' },
  { name: 'रथोद्धता', english: 'Rathoddhatā', aksharas: 11, pattern: 'GLGLLLGLGLG', lakshan: 'रान्नरौ लगलगै रथोद्धता।' },
  { name: 'वंशस्थम्', english: 'Vaṃśastham', aksharas: 12, pattern: 'LGLGGLGLGLGL', lakshan: 'जतौ तु वंशस्थमुदीरितं जरौ।' },
  { name: 'भुजङ्गप्रयातम्', english: 'Bhujaṅgaprayātam', aksharas: 12, pattern: 'LGGLGGLGGLGG', lakshan: 'भुजङ्गप्रयातं चतुर्भिर्यकारैः।' },
  { name: 'द्रुतविलम्बितम्', english: 'Drutavilambitam', aksharas: 12, pattern: 'LLLGLLGLLGLG', lakshan: 'द्रुतविलम्बितमाह नभौ भरौ।' },
  { name: 'तोटकम्', english: 'Toṭakam', aksharas: 12, pattern: 'LLGLLGLLGLLG', lakshan: 'वद तोटकमब्धिसकारयुतम्।' },
  { name: 'वसन्ततिलका', english: 'Vasantatilakā', aksharas: 14, pattern: 'GGLGLLLGLLGLGG', lakshan: 'उक्ता वसन्ततिलका तभजा जगौ गः।' },
  { name: 'मालिनी', english: 'Mālinī', aksharas: 15, pattern: 'LLLLLLGGLGGLGGG', lakshan: 'ननमयययुतेयं मालिनी भोगिलोकैः।' },
  { name: 'शिखरिणी', english: 'Śikhariṇī', aksharas: 17, pattern: 'LGGGGGLGLLLGLGLLG', lakshan: 'रसै रुद्रैश्छिन्ना यमनसभलागः शिखरिणी।' },
  { name: 'हरिणी', english: 'Hariṇī', aksharas: 17, pattern: 'LLLLLGGLGGLGLGLLG', lakshan: 'नसमरसला गः षड्वेदैर्हयैर्हरिणी मता।' },
  { name: 'मन्दाक्रान्ता', english: 'Mandākrāntā', aksharas: 17, pattern: 'GGGGLLLLLGGLGGLGG', lakshan: 'मन्दाक्रान्ता जलधिषडगैर्म्भौ नतौ ताद्गुरू चेत्।' },
  { name: 'पृथ्वी', english: 'Pṛthvī', aksharas: 17, pattern: 'LGLLLGLLGLLGLGLLG', lakshan: 'जसौ जसयला वसुग्रहयतिश्च पृथ्वी गुरुः।' },
  { name: 'शार्दूलविक्रीडितम्', english: 'Śārdūlavikrīḍitam', aksharas: 19, pattern: 'GGGLLGLGLLLGGLGGLGG', lakshan: 'सूर्याश्वैर्यदि मः सजौ सततगाः शार्दूलविक्रीडितम्।' },
  { name: 'स्रग्धरा', english: 'Sragdharā', aksharas: 21, pattern: 'GGGGLGGLGLLLGLLGGGLGG', lakshan: 'म्रभ्नैर्यानां त्रयेण त्रिमुनियतियुता स्रग्धरा कीर्तितेयम्।' },
  { name: 'पुष्पिताग्रा', english: 'Puṣpitāgrā', aksharas: 12, pattern: 'LLLLLLGLGLGG', lakshan: 'अयुजि नयुगरेफतो यकारः।' },
  { name: 'गायत्री (वैदिक)', english: 'Gāyatrī (Vedic)', aksharas: 8, pattern: '........', lakshan: 'त्रिपादष्टका गायत्री (24 अक्षराणि)।' },
];

function cleanToDeva(line: string): string {
  const nfc = (line || '').normalize('NFC').replace(/[\u0951-\u0954\u1CD0-\u1CFF\uA8E0-\uA8F1\u200B-\u200D]/g, '');
  if (/[\u0900-\u097F]/.test(nfc)) return nfc;
  return transliterate(nfc, 'iast', 'devanagari');
}

function isLongDevaVowel(ch: string): boolean {
  return 'आऐईऊऔॠॡएओाीूॄॣेैोौ'.includes(ch);
}

/**
 * Splits a Devanagari verse line (one pāda) into Laghu (L) / Guru (G) syllables
 * using classical Piṅgala / Chandaḥśāstra rules.
 */
export function scanPada(line: string, forceEndGuru = true): ScansionResult {
  const deva = cleanToDeva(line).replace(/[।॥,;:.!?'"“”‘’()[\]\d०-९\-—–]+/g, ' ').replace(/\s+/g, '');
  const syllables: Syllable[] = [];

  let i = 0;
  while (i < deva.length) {
    let chunk = '';
    // Collect onset consonants joined by virama
    while (i < deva.length && DEVA_CONSONANTS.has(deva[i])) {
      chunk += deva[i];
      if (deva[i + 1] === VIRAMA && i + 2 < deva.length && DEVA_CONSONANTS.has(deva[i + 2])) {
        chunk += VIRAMA;
        i += 2;
      } else {
        i++;
        break;
      }
    }

    let vowel = 'अ';
    let hasVowelToken = false;
    if (i < deva.length && DEVA_MATRAS.has(deva[i])) {
      vowel = deva[i];
      chunk += vowel;
      i++;
      hasVowelToken = true;
    } else if (!chunk && i < deva.length && DEVA_VOWELS.has(deva[i])) {
      vowel = deva[i];
      chunk += vowel;
      i++;
      hasVowelToken = true;
    } else if (chunk && deva[i] === VIRAMA) {
      // Trailing halanta consonant merges into previous syllable as a conjunct trigger
      chunk += VIRAMA;
      i++;
      if (syllables.length > 0) {
        const prev = syllables[syllables.length - 1];
        prev.text += chunk;
        prev.weight = 'G';
        prev.reason = 'हलन्त / संयोगपूर्वम्';
      }
      continue;
    }

    if (!chunk && !hasVowelToken) {
      i++;
      continue;
    }

    let isGuru = isLongDevaVowel(vowel) || LONG_VOWELS.has(vowel);
    let reason = isGuru ? 'दीर्घस्वरः' : 'ह्रस्वस्वरः';

    // Trailing anusvāra / visarga
    while (i < deva.length && (deva[i] === 'ं' || deva[i] === 'ः' || deva[i] === 'ँ')) {
      chunk += deva[i];
      if (deva[i] === 'ं' || deva[i] === 'ः') {
        isGuru = true;
        reason = deva[i] === 'ं' ? 'सानुस्वारः' : 'सविसर्गः';
      }
      i++;
    }

    // Look ahead: is the next onset a conjunct cluster (C + ् + C)?
    if (
      i + 2 < deva.length &&
      DEVA_CONSONANTS.has(deva[i]) &&
      deva[i + 1] === VIRAMA &&
      DEVA_CONSONANTS.has(deva[i + 2])
    ) {
      isGuru = true;
      reason = 'संयोगपरम्';
    }

    syllables.push({ text: chunk, weight: isGuru ? 'G' : 'L', reason });
  }

  if (forceEndGuru && syllables.length > 0 && syllables[syllables.length - 1].weight === 'L') {
    syllables[syllables.length - 1].weight = 'G';
    syllables[syllables.length - 1].reason = 'पादान्त-विकल्पेन गुरुः';
  }

  const pattern = syllables.map((s) => s.weight).join('');
  const ganas: string[] = [];
  for (let g = 0; g < pattern.length; g += 3) {
    const tri = pattern.slice(g, g + 3);
    if (tri.length === 3) ganas.push(GANA_MAP[tri] || tri);
    else ganas.push(tri.split('').map((c) => (c === 'G' ? 'ग' : 'ल')).join(''));
  }

  const matras = syllables.reduce((acc, s) => acc + (s.weight === 'G' ? 2 : 1), 0);

  const matchedMeters: ScansionResult['matchedMeters'] = [];
  for (const m of BUILTIN_METERS) {
    if (m.aksharas !== pattern.length) continue;
    let ok = true;
    for (let k = 0; k < m.pattern.length; k++) {
      const want = m.pattern[k];
      if (want !== '.' && want !== pattern[k]) {
        ok = false;
        break;
      }
    }
    if (ok) {
      matchedMeters.push({ name: m.name, english: m.english, match: m.pattern, lakshan: m.lakshan });
    }
  }

  return { line, syllables, pattern, ganas, aksharas: syllables.length, matras, matchedMeters };
}

/**
 * Computes a concise live meter badge name for any verse displayed in the Kāvya Reader.
 */
export function detectVerseMeterBadge(verse: string): string | null {
  const firstPada = (verse || '').split(/[।॥\n]/).map((x) => x.trim()).filter(Boolean)[0];
  if (!firstPada) return null;
  const words = firstPada.split(/\s+/);
  // Check exact line first (for single-pāda 11-21 syllable meters), then half-line (for Anuṣṭubh 8+8)
  const fullScan = scanPada(firstPada, true);
  if (fullScan.matchedMeters.length > 0 && fullScan.aksharas >= 11) {
    return fullScan.matchedMeters[0].name;
  }
  if (fullScan.aksharas === 16 || fullScan.aksharas === 15 || fullScan.aksharas === 17) {
    const half = words.slice(0, Math.ceil(words.length / 2)).join(' ');
    const hs = scanPada(half, true);
    if (hs.aksharas === 8) return 'अनुष्टुप्';
  }
  if (fullScan.matchedMeters.length > 0) return fullScan.matchedMeters[0].name;
  return `${fullScan.aksharas} अक्षराणि`;
}
