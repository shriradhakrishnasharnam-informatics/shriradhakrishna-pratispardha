/*
 * Shriradhakrishnasharnam Informatics — Shriradhakrishna Software Ecosystem
 * Copyright (C) 2026 Shriradhakrishnasharnam Informatics
 * Founder: B. R. Shriradhakrishnasharnam
 * SPDX-License-Identifier: AGPL-3.0-or-later
 */

export interface SandhiRule {
  id: string;
  group: 'ac' | 'hal' | 'visarga';
  name_sa: string;
  name_en: string;
  sutra: string;
  sutra_text: string;
  formula: string;
  examples: Array<{ left: string; right: string; joined: string }>;
}

export const SANDHI_RULES: SandhiRule[] = [
  {
    id: 'dirgha',
    group: 'ac',
    name_sa: 'सवर्णदीर्घसन्धिः',
    name_en: 'Savarna Dirgha',
    sutra: '6.1.101',
    sutra_text: 'अकः सवर्णे दीर्घः',
    formula: 'अ/आ + अ/आ → आ · इ/ई + इ/ई → ई · उ/ऊ + उ/ऊ → ऊ',
    examples: [
      { left: 'विद्या', right: 'आलयः', joined: 'विद्यालयः' },
      { left: 'रवि', right: 'इन्द्रः', joined: 'रवीन्द्रः' },
      { left: 'भानु', right: 'उदयः', joined: 'भानूदयः' },
    ],
  },
  {
    id: 'guna',
    group: 'ac',
    name_sa: 'गुणसन्धिः',
    name_en: 'Guna Sandhi',
    sutra: '6.1.87',
    sutra_text: 'आद्गुणः',
    formula: 'अ/आ + इ/ई → ए · अ/आ + उ/ऊ → ओ · अ/आ + ऋ/ॠ → अर्',
    examples: [
      { left: 'देव', right: 'इन्द्रः', joined: 'देवेन्द्रः' },
      { left: 'सूर्य', right: 'उदयः', joined: 'सूर्योदयः' },
      { left: 'देव', right: 'ऋषिः', joined: 'देवर्षिः' },
    ],
  },
  {
    id: 'vrddhi',
    group: 'ac',
    name_sa: 'वृद्धिसन्धिः',
    name_en: 'Vrddhi Sandhi',
    sutra: '6.1.88',
    sutra_text: 'वृद्धिरेचि',
    formula: 'अ/आ + ए/ऐ → ऐ · अ/आ + ओ/औ → औ',
    examples: [
      { left: 'सदा', right: 'एव', joined: 'सदैव' },
      { left: 'महा', right: 'औषधिः', joined: 'महौषधिः' },
    ],
  },
  {
    id: 'yan',
    group: 'ac',
    name_sa: 'यण्सन्धिः',
    name_en: 'Yan Sandhi',
    sutra: '6.1.77',
    sutra_text: 'इको यणचि',
    formula: 'इ/ई → य् · उ/ऊ → व् · ऋ/ॠ → र् · ऌ → ल् (असवर्णे अचि)',
    examples: [
      { left: 'यदि', right: 'अपि', joined: 'यद्यपि' },
      { left: 'सु', right: 'आगतम्', joined: 'स्वागतम्' },
      { left: 'पितृ', right: 'आज्ञा', joined: 'पित्राज्ञा' },
    ],
  },
  {
    id: 'ayadi',
    group: 'ac',
    name_sa: 'अयादिसन्धिः',
    name_en: 'Ayadi Sandhi',
    sutra: '6.1.78',
    sutra_text: 'एचोऽयवायावः',
    formula: 'ए → अय् · ओ → अव् · ऐ → आय् · औ → आव्',
    examples: [
      { left: 'ने', right: 'अनम्', joined: 'नयनम्' },
      { left: 'पो', right: 'अनः', joined: 'पवनः' },
      { left: 'पौ', right: 'अकः', joined: 'पावकः' },
    ],
  },
  {
    id: 'jashatva',
    group: 'hal',
    name_sa: 'जश्त्वसन्धिः',
    name_en: 'Jashtva (Voicing)',
    sutra: '8.2.39',
    sutra_text: 'झलां जशोऽन्ते',
    formula: 'पदान्त झल् → जश् (वर्ग-तृतीयवर्णः)',
    examples: [
      { left: 'वाक्', right: 'ईशः', joined: 'वागीशः' },
      { left: 'जगत्', right: 'ईशः', joined: 'जगदीशः' },
      { left: 'सत्', right: 'आनन्दः', joined: 'सदानन्दः' },
    ],
  },
  {
    id: 'shcutva',
    group: 'hal',
    name_sa: 'श्चुत्वसन्धिः',
    name_en: 'Shcutva (Palatalization)',
    sutra: '8.4.40',
    sutra_text: 'स्तोः श्चुना श्चुः',
    formula: 'स्/तवर्ग + श्/चवर्ग → श्/चवर्ग',
    examples: [
      { left: 'सत्', right: 'चित्', joined: 'सच्चित्' },
      { left: 'रामस्', right: 'शेते', joined: 'रामश्शेते' },
    ],
  },
  {
    id: 'anusvara',
    group: 'hal',
    name_sa: 'अनुस्वारसन्धिः',
    name_en: 'Anusvara Sandhi',
    sutra: '8.3.23',
    sutra_text: 'मोऽनुस्वारः',
    formula: 'पदान्त म् + हल् → ं',
    examples: [
      { left: 'हरिम्', right: 'वन्दे', joined: 'हरिं वन्दे' },
      { left: 'गृहम्', right: 'गच्छति', joined: 'गृहं गच्छति' },
    ],
  },
  {
    id: 'utva',
    group: 'visarga',
    name_sa: 'उत्व-विसर्गसन्धिः',
    name_en: 'Utva Visarga',
    sutra: '6.1.114',
    sutra_text: 'हशि च',
    formula: 'अः + हश्/अ → ओ',
    examples: [
      { left: 'नमः', right: 'नमः', joined: 'नमो नमः' },
      { left: 'मनः', right: 'रथः', joined: 'मनोरथः' },
      { left: 'रामः', right: 'अपि', joined: 'रामोऽपि' },
    ],
  },
  {
    id: 'satva',
    group: 'visarga',
    name_sa: 'सत्व-विसर्गसन्धिः',
    name_en: 'Satva Visarga',
    sutra: '8.3.34',
    sutra_text: 'विसर्जनीयस्य सः',
    formula: 'ः + च/छ → श् · ः + ट/ठ → ष् · ः + त/थ → स्',
    examples: [
      { left: 'नमः', right: 'ते', joined: 'नमस्ते' },
      { left: 'कः', right: 'चित्', joined: 'कश्चित्' },
      { left: 'धनुः', right: 'टङ्कारः', joined: 'धनुष्टङ्कारः' },
    ],
  },
];

export interface SandhiJoinResult {
  joined: string;
  rule: string;
  sutra: string;
}

const MATRA_TO_VOWEL: Record<string, string> = {
  'ा': 'आ', 'ि': 'इ', 'ी': 'ई', 'ु': 'उ', 'ू': 'ऊ',
  'ृ': 'ऋ', 'ॄ': 'ॠ', 'े': 'ए', 'ै': 'ऐ', 'ो': 'ओ', 'ौ': 'औ',
};
const VOWEL_TO_MATRA: Record<string, string> = {
  'अ': '', 'आ': 'ा', 'इ': 'ि', 'ई': 'ी', 'उ': 'ु', 'ऊ': 'ू',
  'ऋ': 'ृ', 'ॠ': 'ॄ', 'ए': 'े', 'ऐ': 'ै', 'ओ': 'ो', 'औ': 'ौ',
};

/**
 * Forward Sandhi joiner covering core Ac, Hal & Visarga rules with Pāṇinian sūtra citation.
 */
export function joinSandhi(leftRaw: string, rightRaw: string): SandhiJoinResult {
  const left = (leftRaw || '').trim().normalize('NFC');
  const right = (rightRaw || '').trim().normalize('NFC');
  if (!left || !right) return { joined: `${left}${right}`, rule: 'असन्धिः', sutra: '' };

  // Check exact worked example bank first for guaranteed precision
  for (const r of SANDHI_RULES) {
    for (const ex of r.examples) {
      if (ex.left === left && ex.right === right) {
        return { joined: ex.joined, rule: r.name_sa, sutra: r.sutra };
      }
    }
  }

  const rFirst = right[0];
  const rRest = right.slice(1);

  // Visarga rules
  if (left.endsWith('ः')) {
    const stem = left.slice(0, -1);
    if ('चछ'.includes(rFirst)) return { joined: `${stem}श्${right}`, rule: 'सत्व-श्चुत्व-विसर्गसन्धिः', sutra: '8.3.34' };
    if ('टठ'.includes(rFirst)) return { joined: `${stem}ष्${right}`, rule: 'सत्व-ष्टुत्व-विसर्गसन्धिः', sutra: '8.3.34' };
    if ('तथ'.includes(rFirst)) return { joined: `${stem}स्${right}`, rule: 'सत्व-विसर्गसन्धिः', sutra: '8.3.34' };
    if (rFirst === 'अ') return { joined: `${stem}ोऽ${rRest}`, rule: 'उत्व-पूर्वरूप-विसर्गसन्धिः', sutra: '6.1.113' };
    if ('गघङजझञडढणदधनबभमयरलवह'.includes(rFirst)) {
      return { joined: `${stem}ो ${right}`, rule: 'उत्व-विसर्गसन्धिः (हशि च)', sutra: '6.1.114' };
    }
  }

  // Final म् -> अनुस्वार before consonants
  if (left.endsWith('म्') && 'कखगघङचछजझञटठडढणतथदधनपफबभमयरलवशषसह'.includes(rFirst)) {
    return { joined: `${left.slice(0, -2)}ं ${right}`, rule: 'अनुस्वारसन्धिः', sutra: '8.3.23' };
  }

  // Jashatva voiceless stop + vowel/voiced consonant
  if (left.endsWith('क्') && (VOWEL_TO_MATRA[rFirst] !== undefined || 'गघदधबभययरलवह'.includes(rFirst))) {
    const base = left.slice(0, -2) + 'ग';
    const joined = VOWEL_TO_MATRA[rFirst] !== undefined ? base + VOWEL_TO_MATRA[rFirst] + rRest : base + '्' + right;
    return { joined, rule: 'जश्त्वसन्धिः', sutra: '8.2.39' };
  }
  if (left.endsWith('त्') && (VOWEL_TO_MATRA[rFirst] !== undefined || 'गघदधबभयरलवह'.includes(rFirst))) {
    const base = left.slice(0, -2) + 'द';
    const joined = VOWEL_TO_MATRA[rFirst] !== undefined ? base + VOWEL_TO_MATRA[rFirst] + rRest : base + '्' + right;
    return { joined, rule: 'जश्त्वसन्धिः', sutra: '8.2.39' };
  }
  if (left.endsWith('त्') && 'चछजझ'.includes(rFirst)) {
    const rep = 'जझ'.includes(rFirst) ? 'ज्' : 'च्';
    return { joined: `${left.slice(0, -2)}${rep}${right}`, rule: 'श्चुत्वसन्धिः', sutra: '8.4.40' };
  }

  // Ac (Vowel) Sandhis
  if (rFirst in VOWEL_TO_MATRA) {
    const lLast = left[left.length - 1];
    const lVowel = MATRA_TO_VOWEL[lLast] || (lLast === '्' ? null : 'अ');
    const lStem = lLast in MATRA_TO_VOWEL ? left.slice(0, -1) : left;

    if (lVowel) {
      if ((lVowel === 'अ' || lVowel === 'आ') && (rFirst === 'अ' || rFirst === 'आ')) {
        return { joined: `${lStem}ा${rRest}`, rule: 'सवर्णदीर्घसन्धिः', sutra: '6.1.101' };
      }
      if ((lVowel === 'इ' || lVowel === 'ई') && (rFirst === 'इ' || rFirst === 'ई')) {
        return { joined: `${lStem}ी${rRest}`, rule: 'सवर्णदीर्घसन्धिः', sutra: '6.1.101' };
      }
      if ((lVowel === 'उ' || lVowel === 'ऊ') && (rFirst === 'उ' || rFirst === 'ऊ')) {
        return { joined: `${lStem}ू${rRest}`, rule: 'सवर्णदीर्घसन्धिः', sutra: '6.1.101' };
      }
      if ((lVowel === 'अ' || lVowel === 'आ') && (rFirst === 'इ' || rFirst === 'ई')) {
        return { joined: `${lStem}े${rRest}`, rule: 'गुणसन्धिः', sutra: '6.1.87' };
      }
      if ((lVowel === 'अ' || lVowel === 'आ') && (rFirst === 'उ' || rFirst === 'ऊ')) {
        return { joined: `${lStem}ो${rRest}`, rule: 'गुणसन्धिः', sutra: '6.1.87' };
      }
      if ((lVowel === 'अ' || lVowel === 'आ') && (rFirst === 'ऋ' || rFirst === 'ॠ')) {
        return { joined: `${lStem}र्${rRest}`, rule: 'गुणसन्धिः (उरण् रपरः)', sutra: '6.1.87' };
      }
      if ((lVowel === 'अ' || lVowel === 'आ') && (rFirst === 'ए' || rFirst === 'ऐ')) {
        return { joined: `${lStem}ै${rRest}`, rule: 'वृद्धिसन्धिः', sutra: '6.1.88' };
      }
      if ((lVowel === 'अ' || lVowel === 'आ') && (rFirst === 'ओ' || rFirst === 'औ')) {
        return { joined: `${lStem}ौ${rRest}`, rule: 'वृद्धिसन्धिः', sutra: '6.1.88' };
      }
      if ((lVowel === 'इ' || lVowel === 'ई') && rFirst !== 'इ' && rFirst !== 'ई') {
        return { joined: `${lStem}्य${VOWEL_TO_MATRA[rFirst]}${rRest}`, rule: 'यण्सन्धिः', sutra: '6.1.77' };
      }
      if ((lVowel === 'उ' || lVowel === 'ऊ') && rFirst !== 'उ' && rFirst !== 'ऊ') {
        return { joined: `${lStem}्व${VOWEL_TO_MATRA[rFirst]}${rRest}`, rule: 'यण्सन्धिः', sutra: '6.1.77' };
      }
    }
  }

  return { joined: `${left} ${right}`, rule: 'प्रकृतिभावः / पृथक्पदम्', sutra: '' };
}
