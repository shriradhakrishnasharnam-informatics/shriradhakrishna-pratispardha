/*
 * Shriradhakrishnasharnam Informatics — Shriradhakrishna Software Ecosystem
 * Copyright (C) 2026 Shriradhakrishnasharnam Informatics
 * Founder: B. R. Shriradhakrishnasharnam
 * SPDX-License-Identifier: AGPL-3.0-or-later
 */

import type {
  Lang,
  Question,
  SubjectCheatSheet,
  SubjectManifest,
  SubjectMnemonic,
  SubjectStudyGuide,
  SubjectUnitMeta,
} from '../types/models';

export interface LocalizedQuestionView {
  stem: string;
  options: string[];
  explanation: string;
  mnemonic?: string;
  exam_trap_note?: string;
  formula_or_key_fact?: string;
  list_a?: string[];
  list_b?: string[];
  statements?: string[];
  domain: string;
  subtopic?: string;
}

export function resolveContentLang(lang: Lang, studyLang?: string): 'en' | 'hi' | 'sa' | 'en+hi' | 'sa+hi' {
  if (studyLang === 'en+hi' || studyLang === 'sa+hi') return studyLang;
  if (lang === 'hi' || lang === 'sa' || lang === 'en') return lang;
  return 'en';
}

export function localizeQuestion(
  q: Question,
  lang: Lang | 'en+hi' | 'sa+hi',
): LocalizedQuestionView {
  if (lang === 'en') {
    return {
      stem: q.stem,
      options: q.options,
      explanation: q.explanation,
      mnemonic: q.mnemonic,
      exam_trap_note: q.exam_trap_note,
      formula_or_key_fact: q.formula_or_key_fact,
      list_a: q.list_a,
      list_b: q.list_b,
      statements: q.statements,
      domain: q.domain,
      subtopic: q.subtopic,
    };
  }

  if (lang === 'en+hi') {
    const hi = q.language_variants?.hi;
    return {
      stem: hi?.stem && hi.stem !== q.stem ? `${q.stem}\n(${hi.stem})` : q.stem,
      options: q.options.map((opt, i) => (hi?.options?.[i] && hi.options[i] !== opt ? `${opt} / ${hi.options[i]}` : opt)),
      explanation: hi?.explanation && hi.explanation !== q.explanation ? `${q.explanation}\n\n${hi.explanation}` : q.explanation,
      mnemonic: hi?.mnemonic && hi.mnemonic !== q.mnemonic ? `${q.mnemonic ?? ''}\n${hi.mnemonic}`.trim() : q.mnemonic,
      exam_trap_note: hi?.exam_trap_note && hi.exam_trap_note !== q.exam_trap_note ? `${q.exam_trap_note ?? ''}\n${hi.exam_trap_note}`.trim() : q.exam_trap_note,
      formula_or_key_fact: hi?.formula_or_key_fact ?? q.formula_or_key_fact,
      list_a: q.list_a?.map((a, i) => (hi?.list_a?.[i] && hi.list_a[i] !== a ? `${a} (${hi.list_a[i]})` : a)),
      list_b: q.list_b?.map((b, i) => (hi?.list_b?.[i] && hi.list_b[i] !== b ? `${b} (${hi.list_b[i]})` : b)),
      statements: q.statements?.map((st, i) => (hi?.statements?.[i] && hi.statements[i] !== st ? `${st}\n(${hi.statements[i]})` : st)),
      domain: hi?.domain ? `${q.domain} (${hi.domain})` : q.domain,
      subtopic: hi?.subtopic && q.subtopic ? `${q.subtopic} (${hi.subtopic})` : q.subtopic,
    };
  }

  const target: 'hi' | 'sa' = lang === 'sa' || lang === 'sa+hi' ? 'sa' : 'hi';
  const v = q.language_variants?.[target] ?? (target === 'sa' ? q.language_variants?.hi : undefined);
  if (!v) {
    return {
      stem: q.stem,
      options: q.options,
      explanation: q.explanation,
      mnemonic: q.mnemonic,
      exam_trap_note: q.exam_trap_note,
      formula_or_key_fact: q.formula_or_key_fact,
      list_a: q.list_a,
      list_b: q.list_b,
      statements: q.statements,
      domain: q.domain,
      subtopic: q.subtopic,
    };
  }

  if (lang === 'sa+hi') {
    const hi = q.language_variants?.hi;
    const saStem = v.stem ?? q.stem;
    return {
      stem: hi?.stem && hi.stem !== saStem ? `${saStem}\n(${hi.stem})` : saStem,
      options: (v.options?.length === q.options.length ? v.options : q.options),
      explanation: v.explanation ?? q.explanation,
      mnemonic: v.mnemonic ?? q.mnemonic,
      exam_trap_note: v.exam_trap_note ?? q.exam_trap_note,
      formula_or_key_fact: v.formula_or_key_fact ?? q.formula_or_key_fact,
      list_a: v.list_a?.length === q.list_a?.length ? v.list_a : q.list_a,
      list_b: v.list_b?.length === q.list_b?.length ? v.list_b : q.list_b,
      statements: v.statements?.length === q.statements?.length ? v.statements : q.statements,
      domain: v.domain ?? q.domain,
      subtopic: v.subtopic ?? q.subtopic,
    };
  }

  return {
    stem: v.stem || q.stem,
    options: v.options && v.options.length === q.options.length ? v.options : q.options,
    explanation: v.explanation || q.explanation,
    mnemonic: v.mnemonic || q.mnemonic,
    exam_trap_note: v.exam_trap_note || q.exam_trap_note,
    formula_or_key_fact: v.formula_or_key_fact || q.formula_or_key_fact,
    list_a: v.list_a && v.list_a.length === q.list_a?.length ? v.list_a : q.list_a,
    list_b: v.list_b && v.list_b.length === q.list_b?.length ? v.list_b : q.list_b,
    statements: v.statements && v.statements.length === q.statements?.length ? v.statements : q.statements,
    domain: v.domain || q.domain,
    subtopic: v.subtopic || q.subtopic,
  };
}

export function localizeManifest(m: SubjectManifest, lang: Lang): { title: string; secondaryTitle?: string; examName: string } {
  if (lang === 'hi') {
    return {
      title: m.title_hi || m.title_en,
      secondaryTitle: m.title_en,
      examName: m.exam_name_hi || m.exam_name,
    };
  }
  if (lang === 'sa') {
    return {
      title: m.title_sa || m.title_hi || m.title_en,
      secondaryTitle: m.title_hi,
      examName: m.exam_name_sa || m.exam_name_hi || m.exam_name,
    };
  }
  return { title: m.title_en, secondaryTitle: m.title_hi, examName: m.exam_name };
}

export function localizeUnitMeta(u: SubjectUnitMeta, lang: Lang): { code: string; title: string; secondaryTitle?: string; subtopics: string[] } {
  if (lang === 'hi') {
    return {
      code: formatUnitCode(u.code, lang),
      title: u.title_hi || u.title_en,
      secondaryTitle: u.title_en,
      subtopics: u.subtopics_hi && u.subtopics_hi.length ? u.subtopics_hi : u.subtopics,
    };
  }
  if (lang === 'sa') {
    return {
      code: formatUnitCode(u.code, lang),
      title: u.title_sa || u.title_hi || u.title_en,
      secondaryTitle: u.title_hi,
      subtopics: u.subtopics_sa && u.subtopics_sa.length ? u.subtopics_sa : (u.subtopics_hi ?? u.subtopics),
    };
  }
  return {
    code: u.code,
    title: u.title_en,
    secondaryTitle: u.title_hi,
    subtopics: u.subtopics,
  };
}

export function localizeGuide(g: SubjectStudyGuide, lang: Lang) {
  if (lang === 'hi') {
    return {
      unitCode: formatUnitCode(g.unit_code, lang),
      title: g.title_hi || g.title_en,
      secondaryTitle: g.title_en,
      summary: g.summary_hi || g.summary,
      keyConcepts: g.key_concepts_hi?.length ? g.key_concepts_hi : g.key_concepts,
      coreFormulas: g.core_formulas_hi?.length ? g.core_formulas_hi : g.core_formulas,
      highYieldPitfalls: g.high_yield_pitfalls_hi?.length ? g.high_yield_pitfalls_hi : g.high_yield_pitfalls,
    };
  }
  if (lang === 'sa') {
    return {
      unitCode: formatUnitCode(g.unit_code, lang),
      title: g.title_sa || g.title_hi || g.title_en,
      secondaryTitle: g.title_hi,
      summary: g.summary_sa || g.summary_hi || g.summary,
      keyConcepts: g.key_concepts_sa?.length ? g.key_concepts_sa : (g.key_concepts_hi ?? g.key_concepts),
      coreFormulas: g.core_formulas_sa?.length ? g.core_formulas_sa : (g.core_formulas_hi ?? g.core_formulas),
      highYieldPitfalls: g.high_yield_pitfalls_sa?.length ? g.high_yield_pitfalls_sa : (g.high_yield_pitfalls_hi ?? g.high_yield_pitfalls),
    };
  }
  return {
    unitCode: g.unit_code,
    title: g.title_en,
    secondaryTitle: g.title_hi,
    summary: g.summary,
    keyConcepts: g.key_concepts,
    coreFormulas: g.core_formulas,
    highYieldPitfalls: g.high_yield_pitfalls,
  };
}

export function localizeMnemonic(m: SubjectMnemonic, lang: Lang) {
  if (lang === 'hi') {
    return {
      unit: m.unit_hi || formatUnitCode(m.unit, lang),
      title: m.title_hi || m.title,
      hook: m.hook_hi || m.hook,
      expansion: m.expansion_hi || m.expansion,
      examTip: m.exam_tip_hi || m.exam_tip,
    };
  }
  if (lang === 'sa') {
    return {
      unit: m.unit_sa || m.unit_hi || formatUnitCode(m.unit, lang),
      title: m.title_sa || m.title_hi || m.title,
      hook: m.hook_sa || m.hook_hi || m.hook,
      expansion: m.expansion_sa || m.expansion_hi || m.expansion,
      examTip: m.exam_tip_sa || m.exam_tip_hi || m.exam_tip,
    };
  }
  return {
    unit: m.unit,
    title: m.title,
    hook: m.hook,
    expansion: m.expansion,
    examTip: m.exam_tip,
  };
}

export function localizeCheatSheet(cs: SubjectCheatSheet, lang: Lang) {
  if (lang === 'hi') {
    return {
      title: cs.title_hi || cs.title_en,
      secondaryTitle: cs.title_en,
      subtitle: cs.subtitle_hi || cs.subtitle,
      sections: cs.sections_hi?.length ? cs.sections_hi : cs.sections,
    };
  }
  if (lang === 'sa') {
    return {
      title: cs.title_sa || cs.title_hi || cs.title_en,
      secondaryTitle: cs.title_hi,
      subtitle: cs.subtitle_sa || cs.subtitle_hi || cs.subtitle,
      sections: cs.sections_sa?.length ? cs.sections_sa : (cs.sections_hi ?? cs.sections),
    };
  }
  return {
    title: cs.title_en,
    secondaryTitle: cs.title_hi,
    subtitle: cs.subtitle,
    sections: cs.sections,
  };
}

export function formatUnitCode(code: string, lang: Lang): string {
  const m = /^Unit\s+(\d+)$/i.exec(code.trim());
  if (!m) return code;
  if (lang === 'hi') return `इकाई ${m[1]}`;
  if (lang === 'sa') return `एककः ${m[1]}`;
  return `Unit ${m[1]}`;
}

export function formatExamSection(sec: string | undefined, lang: Lang): string {
  if (!sec) return '';
  if (lang === 'hi') {
    if (sec === 'Part A') return 'भाग A';
    if (sec === 'Part B') return 'भाग B';
    if (sec === 'Part C') return 'भाग C';
    if (sec === 'Paper 2') return 'प्रश्नपत्र 2';
    if (sec === 'Paper 1') return 'प्रश्नपत्र 1';
  }
  if (lang === 'sa') {
    if (sec === 'Part A') return 'भागः A';
    if (sec === 'Part B') return 'भागः B';
    if (sec === 'Part C') return 'भागः C';
    if (sec === 'Paper 2') return 'प्रश्नपत्रम् २';
    if (sec === 'Paper 1') return 'प्रश्नपत्रम् १';
  }
  return sec;
}

export function formatQType(qtype: string, lang: Lang): string {
  const mapHi: Record<string, string> = {
    mcq: 'बहुविकल्पीय (MCQ)',
    numerical_mcq: 'संख्यात्मक प्रश्न',
    match_list: 'सूची मिलान',
    assertion_reason: 'कथन-कारण',
    statements_ae: 'कथन विश्लेषण (A–E)',
    multi_concept: 'बहु-अवधारणा',
  };
  const mapSa: Record<string, string> = {
    mcq: 'बहुविकल्प-प्रश्नः',
    numerical_mcq: 'संख्यात्मक-प्रश्नः',
    match_list: 'सूची-मेलनम्',
    assertion_reason: 'कथन-कारणम्',
    statements_ae: 'कथन-परीक्षणम्',
    multi_concept: 'बहु-सिद्धान्तः',
  };
  if (lang === 'hi') return mapHi[qtype] ?? qtype;
  if (lang === 'sa') return mapSa[qtype] ?? qtype;
  return qtype;
}
