/*
 * Shriradhakrishnasharnam Informatics — Shriradhakrishna Software Ecosystem
 * Copyright (C) 2026 Shriradhakrishnasharnam Informatics
 * Founder: B. R. Shriradhakrishnasharnam
 * SPDX-License-Identifier: AGPL-3.0-or-later
 */

import type { DhatuEntry, KoshaEntry, Question, SutraEntry, TopicGuide } from '../types/models';
import { sanskritIncludes } from '../utils/sanskrit/normalizeSanskrit';
import { scanPada } from '../utils/sanskrit/chandas';

export interface AcharyaResponse {
  answer: string;
  citations: Array<{ label: string; detail: string }>;
  honestMissing?: boolean;
}

export interface AcharyaContext {
  sutras: SutraEntry[];
  dhatus: DhatuEntry[];
  kosha: KoshaEntry[];
  guides: TopicGuide[];
  questions: Question[];
}

/**
 * 100% offline, deterministic, citation-verified query assistant.
 * Never fabricates answers — admits honestly when local data lacks an entry.
 */
export function askAcharyaOffline(rawQuery: string, ctx: AcharyaContext): AcharyaResponse {
  const q = rawQuery.trim();
  if (!q) {
    return {
      answer: 'कृपया सूत्रसङ्ख्या (यथा 6.1.87), धातुः (यथा भू / गम्), शब्दार्थः, छन्दः, अथवा विषयनाम पृच्छतु।',
      citations: [],
    };
  }

  // 1. Aṣṭādhyāyī sūtra number lookup (e.g. 2.3.19 or 6.1.87)
  const sutraMatch = q.match(/\b([1-8]\.[1-4]\.\d{1,3})\b/);
  if (sutraMatch) {
    const id = sutraMatch[1];
    const hit = ctx.sutras.find((s) => s.id === id);
    if (hit) {
      return {
        answer: `अष्टाध्यायी ${hit.id}: «${hit.text}»\n\nहिन्दी: ${hit.gloss_hi}\nEnglish: ${hit.gloss_en}\nउदाहरणम्: ${hit.example}`,
        citations: [{ label: `अष्टाध्यायी ${hit.id}`, detail: `${hit.topic} — ${hit.text}` }],
      };
    }
    return {
      answer: `अष्टाध्यायी सूत्र ${id} बण्डलित संक्षिप्त कोशे न प्राप्तम्। व्यवस्था → corpus लोडर द्वारा sanskrit-sahitya/reference/ashtadhyayi.json लोड करें।`,
      citations: [],
      honestMissing: true,
    };
  }

  // 2. Meter scan trigger
  if (/छन्द|meter|chandas|scan|लघु|गुरु/i.test(q) && /[\u0900-\u097F]/.test(q)) {
    const verse = q.replace(/छन्द.*?:|meter.*?:|chandas.*?:/i, '').trim();
    const res = scanPada(verse, true);
    const matched = res.matchedMeters.length
      ? res.matchedMeters.map((m) => `${m.name} (${m.english})`).join(', ')
      : 'अनिर्दिष्ट / मुक्त छन्द';
    return {
      answer: `अक्षरसङ्ख्या: ${res.aksharas} · मात्राः: ${res.matras}\nगणः: ${res.ganas.join('-')}\nलघु-गुरु: ${res.pattern}\nसम्भावित छन्दः: ${matched}`,
      citations: [{ label: 'पिङ्गल छन्दःशास्त्र नियम', detail: 'Chandas Analyzer (Offline Laghu-Guru Engine)' }],
    };
  }

  // 3. Dhātu lookup
  const dhatuHits = ctx.dhatus.filter((d) => sanskritIncludes(`${d.root} ${d.aupadeshik} ${d.meaning_en} ${d.meaning_hi}`, q)).slice(0, 2);
  if (dhatuHits.length > 0 && (/धातु|dhatu|root|लट्|लकार|रूप/i.test(q) || q.replace(/√/g, '').trim().length <= 4)) {
    const d = dhatuHits[0];
    const lat = d.lakaras['लट्'];
    return {
      answer: `√${d.root} (${d.aupadeshik}, गणः ${d.gana}, ${d.pada}) — ${d.meaning_hi} / ${d.meaning_en}\nलट् (प्रथमपुरुष): ${lat ? `${lat['3s']} · ${lat['3d']} · ${lat['3p']}` : '—'}\nकृदन्त: क्त=${d.krdantas.kta}, क्त्वा=${d.krdantas.ktva}, तुमुन्=${d.krdantas.tumun}\nप्रक्रिया: ${d.prakriya_note}`,
      citations: d.sutras.slice(0, 3).map((sid) => ({ label: `अष्टाध्यायी ${sid}`, detail: `√${d.root} प्रक्रिया सूत्र` })),
    };
  }

  // 4. Koṣa / dictionary lookup
  const koshaHits = ctx.kosha.filter((k) => sanskritIncludes(`${k.word} ${k.meaning_en} ${k.meaning_hi}`, q)).slice(0, 3);
  if (koshaHits.length > 0) {
    const lines = koshaHits.map((k) => `• ${k.word} (${k.gender}, ${k.varga}): ${k.meaning_hi} / ${k.meaning_en}`);
    return {
      answer: `कोश-सन्दर्भाः:\n${lines.join('\n')}`,
      citations: koshaHits.map((k) => ({ label: k.word, detail: k.citation || 'एकीकृत-कोशः' })),
    };
  }

  // 5. Topic guide lookup
  const guideHits = ctx.guides.filter((g) => sanskritIncludes(`${g.title_sa} ${g.title_hi} ${g.title_en} ${g.summary_en} ${g.summary_hi}`, q)).slice(0, 2);
  if (guideHits.length > 0) {
    const g = guideHits[0];
    return {
      answer: `${g.title_sa} (${g.title_en})\n\n${g.summary_hi}\n${g.summary_en}\n\nमुख्य बिन्दवः:\n${g.key_points.slice(0, 4).map((x) => `• ${x}`).join('\n')}`,
      citations: [{ label: g.title_sa, detail: g.citation }],
    };
  }

  // 6. Question bank lookup
  const qHits = ctx.questions.filter((item) => sanskritIncludes(`${item.stem} ${item.explanation}`, q)).slice(0, 2);
  if (qHits.length > 0) {
    const item = qHits[0];
    return {
      answer: `सम्बद्ध प्रश्नः: ${item.stem}\nसही उत्तरम्: ${item.options[item.correct_index]}\n\nव्याख्या: ${item.explanation}`,
      citations: [{ label: item.citation.work_title, detail: item.citation.locus }],
    };
  }

  // 7. Honest admission when not in local data
  return {
    answer: `इस प्रश्न का सत्यापित स्थानीय उत्तर वर्तमान ऑफ़लाइन कोश में उपलब्ध नहीं है। (मैं अनुमान या काल्पनिक उद्धरण नहीं बनाता।) कृपया भिन्न कीवर्ड से खोजें, सूत्र संख्या (जैसे 6.1.87) लिखें, अथवा व्यवस्था → sanskrit-sahitya से पूर्ण ग्रन्थ लोड करें।`,
    citations: [],
    honestMissing: true,
  };
}
