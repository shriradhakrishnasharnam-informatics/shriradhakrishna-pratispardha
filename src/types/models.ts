/*
 * Shriradhakrishnasharnam Informatics — Shriradhakrishna Software Ecosystem
 * Copyright (C) 2026 Shriradhakrishnasharnam Informatics
 * Founder: B. R. Shriradhakrishnasharnam
 * SPDX-License-Identifier: AGPL-3.0-or-later
 */

export type Lang = 'sa' | 'hi' | 'en';
export type StudyLang = 'en' | 'hi' | 'sa' | 'en+hi' | 'sa+hi';
export type ScriptType = 'devanagari' | 'iast' | 'iso15919' | 'slp1' | 'itrans';
export type PhoneticScheme = 'itrans' | 'hk' | 'iast-phonetic' | 'native';
export type ThemeId = 'agni' | 'parchment' | 'indigo' | 'emerald' | 'grayscale';
export type ColorMode = 'light' | 'dark' | 'system';
export type IconStyle = 'filled-gradient' | 'duotone-glass' | 'gradient-stroke' | 'monochrome';
export type SubjectId = 'physics' | 'botany' | 'computer-science';
export type DisciplineId = 'sanskrit' | SubjectId;
export type ExamSection = 'Part A' | 'Part B' | 'Part C' | 'Paper 1' | 'Paper 2';
export type ExamTrack =
  | 'net-73'
  | 'net-25'
  | 'ap-sanskrit'
  | 'tgt-pgt'
  | 'upsc-opt'
  | 'phd'
  | 'csir-net-physics'
  | 'ugc-csir-net-botany'
  | 'ugc-net-cs';
export type QuestionType =
  | 'mcq'
  | 'numerical_mcq'
  | 'match_list'
  | 'assertion_reason'
  | 'statements_ae'
  | 'passage_child'
  | 'pangkti'
  | 'chronology'
  | 'tika_compare'
  | 'vakyashuddhi'
  | 'multi_concept';

export type NavRoute =
  | 'home'
  | 'curriculum'
  | 'library'
  | 'pyq'
  | 'exam'
  | 'drills'
  | 'subjects'
  | 'mnemonics'
  | 'tools'
  | 'dialogues'
  | 'atlas'
  | 'vault'
  | 'acharya'
  | 'settings';

export interface Citation {
  book_id?: string;
  work_title: string;
  locus: string;
  excerpt_sa?: string;
  author?: string;
  tika?: string;
}

export interface Question {
  id: string;
  subject?: DisciplineId;
  exam_section?: ExamSection;
  track: ExamTrack[];
  domain: string;
  unit?: string;
  subtopic?: string;
  difficulty: 1 | 2 | 3 | 4;
  type: QuestionType;
  language_variants?: Partial<Record<'sa' | 'hi' | 'en', {
    stem?: string;
    options?: string[];
    explanation?: string;
    mnemonic?: string;
    exam_trap_note?: string;
    formula_or_key_fact?: string;
    list_a?: string[];
    list_b?: string[];
    statements?: string[];
    domain?: string;
    subtopic?: string;
  }>>;
  stem: string;
  passage_id?: string;
  passage_text?: string;
  list_a?: string[];
  list_b?: string[];
  statements?: string[];
  options: string[];
  correct_index: number;
  explanation: string;
  other_options?: string;
  mnemonic?: string;
  formula_or_key_fact?: string;
  key_flag?: boolean;
  citation: Citation;
  tags?: string[];
  exam_trap_note?: string;
  source_kind: 'original' | 'corpus_generated' | 'community_verified';
  license: string;
}

export interface SubjectUnitMeta {
  number: number;
  code: string;
  file: string;
  title_en: string;
  title_hi: string;
  title_sa: string;
  question_count: number;
  bytes: number;
  subtopics: string[];
  subtopics_hi?: string[];
  subtopics_sa?: string[];
}

export interface SubjectManifest {
  subject: SubjectId;
  title_en: string;
  title_hi: string;
  title_sa: string;
  exam_name: string;
  exam_name_hi?: string;
  exam_name_sa?: string;
  track: ExamTrack;
  version: string;
  license: string;
  total_questions: number;
  total_bytes: number;
  study_guides_count: number;
  study_guides_bytes: number;
  mnemonics_count: number;
  mnemonics_bytes: number;
  cheatsheets_count: number;
  cheatsheets_bytes: number;
  units: SubjectUnitMeta[];
}

export interface SubjectMnemonic {
  id: string;
  subject: DisciplineId;
  unit: string;
  unit_hi?: string;
  unit_sa?: string;
  title: string;
  title_hi?: string;
  title_sa?: string;
  hook: string;
  hook_hi?: string;
  hook_sa?: string;
  expansion: string;
  expansion_hi?: string;
  expansion_sa?: string;
  exam_tip: string;
  exam_tip_hi?: string;
  exam_tip_sa?: string;
  formula?: string;
  tags?: string[];
}

export interface SubjectStudyGuide {
  id: string;
  subject: SubjectId;
  unit_number: number;
  unit_code: string;
  title_en: string;
  title_hi: string;
  title_sa?: string;
  summary: string;
  summary_hi?: string;
  summary_sa?: string;
  key_concepts: Array<{ heading: string; content: string }>;
  key_concepts_hi?: Array<{ heading: string; content: string }>;
  key_concepts_sa?: Array<{ heading: string; content: string }>;
  core_formulas: Array<{ label: string; expr: string; note: string }>;
  core_formulas_hi?: Array<{ label: string; expr: string; note: string }>;
  core_formulas_sa?: Array<{ label: string; expr: string; note: string }>;
  high_yield_pitfalls: string[];
  high_yield_pitfalls_hi?: string[];
  high_yield_pitfalls_sa?: string[];
  reference_books: string[];
}

export interface SubjectCheatSheet {
  id: string;
  subject: SubjectId;
  number: number;
  title_en: string;
  title_hi: string;
  title_sa?: string;
  subtitle: string;
  subtitle_hi?: string;
  subtitle_sa?: string;
  sections: Array<{ heading: string; rows: Array<[string, string, string]> }>;
  sections_hi?: Array<{ heading: string; rows: Array<[string, string, string]> }>;
  sections_sa?: Array<{ heading: string; rows: Array<[string, string, string]> }>;
}

export interface ExamSectionBlueprint {
  name: string;
  examSectionFilter?: ExamSection[];
  totalQuestions: number;
  maxAttempt: number;
  marksPerCorrect: number;
  negativePenalty: number; // absolute marks deducted per wrong answer
}

export interface SvadhyayaGem {
  id: string;
  category: 'subhashita' | 'sutra' | 'nyaya';
  text_sa: string;
  commentary_sa: string;
  meaning_hi: string;
  meaning_en: string;
  anvaya?: string;
  sandhi_note?: string;
  author: string;
  work: string;
  locus: string;
  topic: string;
  book_id?: string;
}

export interface DhatuConjugation {
  '3s': string; '3d': string; '3p': string;
  '2s': string; '2d': string; '2p': string;
  '1s': string; '1d': string; '1p': string;
}

export interface DhatuEntry {
  id: string;
  root: string;
  aupadeshik: string;
  gana: number;
  pada: 'P' | 'A' | 'U';
  meaning_en: string;
  meaning_hi: string;
  meaning_sa: string;
  is_research: boolean;
  is_dvikarmaka: boolean;
  lakaras: Record<string, DhatuConjugation>;
  passive: string;
  causative: string;
  desiderative: string;
  krdantas: {
    kta: string;
    ktavatu: string;
    ktva: string;
    lyap: string;
    tumun: string;
    shatr: string;
    shanach: string;
    tavyat: string;
    aniyar: string;
  };
  prakriya_note: string;
  sutras: string[];
}

export interface CurriculumLesson {
  id: string;
  title_sa: string;
  title_hi: string;
  title_en: string;
  concept_sa: string;
  concept_hi: string;
  concept_en: string;
  examples: { sa: string; decode: string; note: string }[];
  workbook: { prompt: string; answer: string; hint: string }[];
}

export interface CurriculumTier {
  id: string;
  number: number;
  title_sa: string;
  title_hi: string;
  title_en: string;
  subtitle_en: string;
  subtitle_hi: string;
  subtitle_sa: string;
  lessons: CurriculumLesson[];
  readiness_quiz: { stem: string; options: string[]; correct_index: number; explanation: string }[];
}

export interface DialogueTurn {
  speaker: string;
  sa: string;
  en: string;
  hi: string;
  grammar_note: string;
  sutras: string[];
}

export interface Dialogue {
  id: string;
  group: 'academic' | 'campus';
  title_sa: string;
  title_hi: string;
  title_en: string;
  context_sa: string;
  context_en: string;
  vocabulary: { term: string; root_note: string; meaning_en: string; meaning_hi: string }[];
  turns: DialogueTurn[];
}

export interface ThesisFrame {
  id: string;
  category: string;
  sa: string;
  hi: string;
  en: string;
  usage_note: string;
}

export interface TopicGuide {
  id: string;
  domain: string;
  title_sa: string;
  title_hi: string;
  title_en: string;
  summary_en: string;
  summary_hi: string;
  key_points: string[];
  table?: { headers: string[]; rows: string[][] };
  citation: string;
  self_check: { q: string; a: string };
}

export interface CheatSheet {
  id: string;
  number: number;
  title_sa: string;
  title_en: string;
  domain: string;
  sections: { heading: string; rows: [string, string, string][] }[];
}

export interface LineageNode {
  id: string;
  label: string;
  period?: string;
  work?: string;
  children?: LineageNode[];
}

export interface LineageTree {
  id: string;
  title_sa: string;
  title_en: string;
  title_hi: string;
  description: string;
  root: LineageNode;
}

export interface Monograph {
  id: string;
  domain: string;
  title_sa: string;
  title_en: string;
  title_hi: string;
  author: string;
  abstract: string;
  sections: { heading: string; body: string; citation?: string }[];
  footnotes: string[];
}

export interface BookEntry {
  n: string;
  v: string;
  padaccheda?: string;
  anvaya?: string;
  bhavartha_hi?: string;
  bhavartha_en?: string;
  commentaries?: { name: string; author: string; text: string; pratikas?: { lemma: string; note: string }[] }[];
}

export interface BookSection {
  name: string;
  entries: BookEntry[];
}

export interface BookEdition {
  id: string;
  title: string;
  title_en?: string;
  author: string;
  genre: 'shastra' | 'mahakavya' | 'khandakavya' | 'gadya' | 'nataka' | 'stotra' | 'itihasa';
  domain: string;
  sections: BookSection[];
}

export interface GuidedCourse {
  id: string;
  title_sa: string;
  title_en: string;
  author: string;
  domain: string;
  slides: { title: string; verse_sa?: string; explanation: string; key_term: string }[];
  quiz: { stem: string; options: string[]; correct_index: number; explanation: string }[];
}

export interface SutraEntry {
  id: string;
  text: string;
  topic: string;
  gloss_hi: string;
  gloss_en: string;
  example: string;
}

export interface ChandasMeter {
  name: string;
  english: string;
  akshar_per_pada: number;
  pattern: string; // L / G
  gana: string;
  yati: string;
  lakshan: string;
  example: string;
}

export interface KoshaEntry {
  word: string;
  gender: string;
  varga: string;
  meaning_en: string;
  meaning_hi: string;
  meaning_sa: string;
  citation?: string;
}

export interface DomainInfo {
  id: string;
  number: number;
  title_sa: string;
  title_hi: string;
  title_en: string;
  description: string;
  tracks: ExamTrack[];
  weight_net73: number;
  weight_net25: number;
}

export interface SRSCard {
  id: string;
  deck: 'kanthapatha' | 'grammar' | 'exam' | 'mnemonics';
  front: string;
  back: string;
  citation?: string;
  interval: number;
  repetition: number;
  ease: number;
  dueAt: number;
  lastQuality?: number;
}

export interface MistakeEntry {
  id: string;
  questionId: string;
  stem: string;
  domain: string;
  selectedIndex: number;
  correctIndex: number;
  tag: 'स्मृति-दोष' | 'सूत्र-भ्रम' | 'शीघ्रता-त्रुटि' | 'तर्क-दोष';
  note: string;
  timestamp: number;
}

export interface ExamAttempt {
  id: string;
  title: string;
  preset: string;
  total: number;
  answered: number;
  correct: number;
  wrong: number;
  score: number;
  maxScore: number;
  negMark: number;
  timeSec: number;
  timestamp: number;
  byDomain: Record<string, { total: number; correct: number }>;
  wrongIds: string[];
}

export interface ScholarDraft {
  id: string;
  title: string;
  content: string;
  updatedAt: number;
}

export interface SlideDeck {
  id: string;
  title: string;
  updatedAt: number;
  slides: { id: string; kind: 'title' | 'verse' | 'table' | 'bullets'; heading: string; body: string; citation?: string }[];
}

export interface UserPreferences {
  lang: Lang;
  studyLang: StudyLang;
  script: ScriptType;
  stripVedicAccents: boolean;
  phoneticScheme: PhoneticScheme;
  theme: ThemeId;
  colorMode: ColorMode;
  iconStyle: IconStyle;
  fontScale: number;
  track: ExamTrack;
  discipline?: DisciplineId;
  panchangCity: string;
  corpusSource: 'auto' | 'local' | 'jsdelivr' | 'raw' | 'offline';
  onboarded: boolean;
  sprintDaysCompleted: string[];
  targetScore: number;
  byokEnabled: boolean;
  byokEndpoint: string;
  byokKey: string;
  lastOpenRef?: { label: string; route: NavRoute; id?: string };
}
