/*
 * Shriradhakrishnasharnam Informatics — Shriradhakrishna Software Ecosystem
 * Copyright (C) 2026 Shriradhakrishnasharnam Informatics
 * Founder: B. R. Shriradhakrishnasharnam
 * SPDX-License-Identifier: AGPL-3.0-or-later
 */

export interface PyqOption {
  label: string;
  text: string;
}

export interface PyqQuestion {
  num: number;
  stem: string;
  options: PyqOption[];
  answer?: string;
  answerNote?: string;
  keyFlag?: boolean;
  explanation?: string;
  otherOptions?: string;
  mnemonic?: string;
  part?: string;
  passageId?: string;
  tables?: string[][][];
}

export type PyqBlock =
  | { type: 'heading'; text: string }
  | { type: 'p'; text: string }
  | { type: 'table'; rows: string[][] };

export interface PyqPaper {
  id: string;
  code: string;
  section: number;
  kind: 'objective' | 'solved_guide' | 'descriptive' | 'notes';
  title: string;
  meta: string;
  year: number | null;
  durationMins: number;
  negativeMark: number;
  maxMarks: number | null;
  questionCount: number;
  answeredCount?: number;
  explainedCount?: number;
  otherOptionsCount?: number;
  mnemonicCount?: number;
  flaggedCount?: number;
  passages?: Record<string, string>;
  questions?: PyqQuestion[];
  blocks?: PyqBlock[];
}

export interface PyqPaperSummary {
  id: string;
  code: string;
  kind: PyqPaper['kind'];
  title: string;
  meta: string;
  year: number | null;
  durationMins: number;
  negativeMark: number;
  maxMarks: number | null;
  questionCount: number;
  answeredCount: number;
  explainedCount: number;
  otherOptionsCount: number;
  mnemonicCount: number;
  flaggedCount: number;
}

export interface PyqSectionMeta {
  id: string;
  num: number;
  slug: string;
  group: 'phd' | 'sanskrit' | 'gs' | 'bpsc' | 'cs' | 'pe';
  title_en: string;
  title_hi: string;
  title_sa: string;
  subtitle_en: string;
  file: string;
  paperCount: number;
  questionCount: number;
  sizeKB: number;
  papers: PyqPaperSummary[];
}

export interface PyqIndex {
  license: string;
  edition: string;
  totalSections: number;
  totalPapers: number;
  totalObjectiveQuestions: number;
  totalAnswered: number;
  totalExplained: number;
  totalOtherOptions: number;
  totalMnemonics: number;
  totalFlagged: number;
  sections: PyqSectionMeta[];
}

export interface PyqSectionPack {
  license: string;
  source: string;
  section: Omit<PyqSectionMeta, 'file' | 'paperCount' | 'questionCount' | 'sizeKB' | 'papers'>;
  papers: PyqPaper[];
}
