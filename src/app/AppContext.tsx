/*
 * Shriradhakrishnasharnam Informatics — Shriradhakrishna Software Ecosystem
 * Copyright (C) 2026 Shriradhakrishnasharnam Informatics
 * Founder: B. R. Shriradhakrishnasharnam
 * SPDX-License-Identifier: AGPL-3.0-or-later
 */

import React, { createContext, useCallback, useContext, useEffect, useMemo, useRef, useState } from 'react';
import type {
  BookEdition,
  ChandasMeter,
  CheatSheet,
  Citation,
  CurriculumTier,
  DhatuEntry,
  Dialogue,
  DisciplineId,
  DomainInfo,
  ExamAttempt,
  ExamSectionBlueprint,
  GuidedCourse,
  KoshaEntry,
  LineageTree,
  MistakeEntry,
  Monograph,
  NavRoute,
  Question,
  SRSCard,
  SutraEntry,
  SvadhyayaGem,
  ThesisFrame,
  TopicGuide,
  UserPreferences,
} from '../types/models';
import { fetchLocalPack } from '../services/corpusLoader';
import { loadPrefs, purgeLegacyCaches, savePrefs, vaultGetAll, vaultPut } from '../services/vault';
import type { SearchDoc } from '../workers/searchWorker';
import { createSRSCard } from '../utils/sm2';

export interface AppDataBundle {
  domains: DomainInfo[];
  questions: Question[];
  gems: SvadhyayaGem[];
  tiers: CurriculumTier[];
  dhatus: DhatuEntry[];
  dialogues: Dialogue[];
  thesisFrames: ThesisFrame[];
  guides: TopicGuide[];
  cheatSheets: CheatSheet[];
  lineages: LineageTree[];
  monographs: Monograph[];
  sutras: SutraEntry[];
  meters: ChandasMeter[];
  kosha: KoshaEntry[];
  books: BookEdition[];
  guidedCourses: GuidedCourse[];
}

export interface LaunchExamOptions {
  preset?: string;
  durationSec?: number;
  sections?: Array<{ blueprint: ExamSectionBlueprint; questions: Question[] }>;
  applyNegative?: boolean;
}

export interface PendingExamPreset {
  title: string;
  questions: Question[];
  negMark: number;
  preset?: string;
  durationSec?: number;
  sections?: Array<{ blueprint: ExamSectionBlueprint; questions: Question[] }>;
  applyNegative?: boolean;
}

export interface AppContextValue {
  loading: boolean;
  error: string | null;
  data: AppDataBundle;
  customBooks: BookEdition[];
  customQuestions: Question[];
  allQuestions: Question[];
  allBooks: BookEdition[];
  prefs: UserPreferences;
  updatePrefs: (patch: Partial<UserPreferences>) => void;
  activeDiscipline: DisciplineId;
  setDiscipline: (d: DisciplineId) => void;
  route: NavRoute;
  routeParam: string | null;
  navigate: (r: NavRoute, param?: string | null) => void;
  citation: Citation | null;
  citationOpen: boolean;
  openCitation: (c: Citation) => void;
  closeCitation: () => void;
  quickJumpOpen: boolean;
  setQuickJumpOpen: (v: boolean) => void;
  searchWorker: (q: string) => Promise<SearchDoc[]>;
  appendSearchDocs: (docs: SearchDoc[]) => void;
  audioText: string | null;
  playAudio: (text: string) => void;
  stopAudio: () => void;
  toast: (msg: string) => void;
  toastMsg: string | null;
  srsCards: SRSCard[];
  addSRSCard: (deck: SRSCard['deck'], front: string, back: string, citation?: string, id?: string) => Promise<void>;
  refreshVault: () => Promise<void>;
  mistakes: MistakeEntry[];
  attempts: ExamAttempt[];
  completedLessons: string[];
  toggleLessonComplete: (lessonId: string) => Promise<void>;
  pendingLekhaniInsert: string | null;
  sendToLekhani: (text: string) => void;
  consumeLekhaniInsert: () => string | null;
  pendingExamPreset: PendingExamPreset | null;
  launchExam: (title: string, questions: Question[], negMark?: number, opts?: LaunchExamOptions) => void;
  consumeExamPreset: () => void;
}

const EMPTY_DATA: AppDataBundle = {
  domains: [], questions: [], gems: [], tiers: [], dhatus: [], dialogues: [], thesisFrames: [],
  guides: [], cheatSheets: [], lineages: [], monographs: [], sutras: [], meters: [], kosha: [],
  books: [], guidedCourses: [],
};

const AppContext = createContext<AppContextValue | null>(null);

export const AppProvider: React.FC<{ children: React.ReactNode }> = ({ children }) => {
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [data, setData] = useState<AppDataBundle>(EMPTY_DATA);
  const [prefs, setPrefs] = useState<UserPreferences>(() => loadPrefs());
  const [route, setRoute] = useState<NavRoute>('home');
  const [routeParam, setRouteParam] = useState<string | null>(null);
  const [citation, setCitation] = useState<Citation | null>(null);
  const [citationOpen, setCitationOpen] = useState(false);
  const [quickJumpOpen, setQuickJumpOpen] = useState(false);
  const [audioText, setAudioText] = useState<string | null>(null);
  const [toastMsg, setToastMsg] = useState<string | null>(null);

  const [srsCards, setSrsCards] = useState<SRSCard[]>([]);
  const [mistakes, setMistakes] = useState<MistakeEntry[]>([]);
  const [attempts, setAttempts] = useState<ExamAttempt[]>([]);
  const [customBooks, setCustomBooks] = useState<BookEdition[]>([]);
  const [customQuestions, setCustomQuestions] = useState<Question[]>([]);
  const [completedLessons, setCompletedLessons] = useState<string[]>([]);
  const [pendingLekhaniInsert, setPendingLekhaniInsert] = useState<string | null>(null);
  const [pendingExamPreset, setPendingExamPreset] = useState<AppContextValue['pendingExamPreset']>(null);

  const workerRef = useRef<Worker | null>(null);
  const reqIdRef = useRef(0);
  const pendingQueriesRef = useRef<Map<number, (rows: SearchDoc[]) => void>>(new Map());
  const toastTimerRef = useRef<number | null>(null);

  const toast = useCallback((msg: string) => {
    const hasCore = /shriradhakrishna|श्रीराधाकृष्ण/i.test(msg);
    const prefix = prefs.lang === 'hi' ? 'श्रीराधाकृष्ण · ' : prefs.lang === 'sa' ? 'श्रीराधाकृष्णः · ' : 'Shriradhakrishna · ';
    setToastMsg(hasCore ? msg : `${prefix}${msg}`);
    if (toastTimerRef.current) window.clearTimeout(toastTimerRef.current);
    toastTimerRef.current = window.setTimeout(() => setToastMsg(null), 2800);
  }, [prefs.lang]);

  const updatePrefs = useCallback((patch: Partial<UserPreferences>) => {
    setPrefs((prev) => {
      const next = { ...prev, ...patch };
      if (patch.lang && !patch.studyLang) {
        const disc = next.discipline ?? 'sanskrit';
        if (disc === 'sanskrit') {
          next.studyLang = patch.lang === 'en' ? 'en' : patch.lang === 'sa' ? 'sa' : 'sa+hi';
        } else {
          next.studyLang = patch.lang;
        }
      }
      savePrefs(next);
      return next;
    });
  }, []);

  const activeDiscipline: DisciplineId = prefs.discipline ?? 'sanskrit';

  const setDiscipline = useCallback((d: DisciplineId) => {
    const trackMap: Record<DisciplineId, UserPreferences['track']> = {
      sanskrit: 'net-73',
      physics: 'csir-net-physics',
      botany: 'ugc-csir-net-botany',
      'computer-science': 'ugc-net-cs',
    };
    setPrefs((prev) => {
      const studyLang: UserPreferences['studyLang'] = d === 'sanskrit'
        ? (prev.lang === 'en' ? 'en' : prev.lang === 'sa' ? 'sa' : 'sa+hi')
        : prev.lang;
      const next = { ...prev, discipline: d, track: trackMap[d], studyLang };
      savePrefs(next);
      return next;
    });
  }, []);

  // Apply theme, mode, icon style, font scale, and document lang
  useEffect(() => {
    const html = document.documentElement;
    html.setAttribute('data-theme', prefs.theme);
    const resolvedMode =
      prefs.colorMode === 'system'
        ? window.matchMedia?.('(prefers-color-scheme: dark)').matches
          ? 'dark'
          : 'light'
        : prefs.colorMode;
    html.setAttribute('data-mode', resolvedMode);
    html.setAttribute('data-icon-style', prefs.iconStyle);
    html.style.setProperty('--user-scale', String(prefs.fontScale / 100));
    html.lang = prefs.lang;
  }, [prefs.theme, prefs.colorMode, prefs.iconStyle, prefs.fontScale, prefs.lang]);

  const refreshVault = useCallback(async () => {
    const [srs, ms, at, cb, cq, cp] = await Promise.all([
      vaultGetAll<SRSCard>('srs'),
      vaultGetAll<MistakeEntry>('mistakes'),
      vaultGetAll<ExamAttempt>('attempts'),
      vaultGetAll<BookEdition>('books'),
      vaultGetAll<Question>('customQuestions'),
      vaultGetAll<{ id: string; completed: boolean }>('curriculumProgress'),
    ]);
    setSrsCards(srs);
    setMistakes(ms.sort((a, b) => b.timestamp - a.timestamp));
    setAttempts(at.sort((a, b) => b.timestamp - a.timestamp));
    setCustomBooks(cb);
    setCustomQuestions(cq);
    setCompletedLessons(cp.filter((x) => x.completed).map((x) => x.id));
  }, []);

  // Load all 16 bundled offline packs in parallel + init IndexedDB
  useEffect(() => {
    let cancelled = false;
    (async () => {
      try {
        await purgeLegacyCaches();
        const [
          domains, qPack, gems, tiers, dhatus, dialogues, thesisFrames,
          guides, cheatSheets, lineages, monographs, sutras, meters, kosha, books, guidedCourses,
        ] = await Promise.all([
          fetchLocalPack<{ domains: DomainInfo[] }>('domains.json'),
          fetchLocalPack<{ questions: Question[] }>('questions-core.json'),
          fetchLocalPack<{ gems: SvadhyayaGem[] }>('svadhyaya.json'),
          fetchLocalPack<{ tiers: CurriculumTier[] }>('curriculum-11-tiers.json'),
          fetchLocalPack<{ dhatus: DhatuEntry[] }>('dhatus-108.json'),
          fetchLocalPack<{ dialogues: Dialogue[] }>('dialogues-15.json'),
          fetchLocalPack<{ frames: ThesisFrame[] }>('thesis-frames-96.json'),
          fetchLocalPack<{ guides: TopicGuide[] }>('topic-guides-52.json'),
          fetchLocalPack<{ sheets: CheatSheet[] }>('cheat-sheets-10.json'),
          fetchLocalPack<{ trees: LineageTree[] }>('lineages-5.json'),
          fetchLocalPack<{ monographs: Monograph[] }>('monographs-6.json'),
          fetchLocalPack<{ sutras: SutraEntry[] }>('ashtadhyayi-core.json'),
          fetchLocalPack<{ meters: ChandasMeter[] }>('chandas-32.json'),
          fetchLocalPack<{ entries: KoshaEntry[] }>('kosha-core.json'),
          fetchLocalPack<{ books: BookEdition[] }>('sample-books.json'),
          fetchLocalPack<{ courses: GuidedCourse[] }>('guided-courses.json'),
        ]);
        if (cancelled) return;
        setData({
          domains: domains.domains,
          questions: qPack.questions,
          gems: gems.gems,
          tiers: tiers.tiers,
          dhatus: dhatus.dhatus,
          dialogues: dialogues.dialogues,
          thesisFrames: thesisFrames.frames,
          guides: guides.guides,
          cheatSheets: cheatSheets.sheets,
          lineages: lineages.trees,
          monographs: monographs.monographs,
          sutras: sutras.sutras,
          meters: meters.meters,
          kosha: kosha.entries,
          books: books.books,
          guidedCourses: guidedCourses.courses,
        });
        await refreshVault();
      } catch (e) {
        if (!cancelled) setError(e instanceof Error ? e.message : String(e));
      } finally {
        if (!cancelled) setLoading(false);
      }
    })();
    return () => { cancelled = true; };
  }, [refreshVault]);

  const allQuestions = useMemo(() => [...data.questions, ...customQuestions], [data.questions, customQuestions]);
  const allBooks = useMemo(() => [...data.books, ...customBooks], [data.books, customBooks]);

  // Build dedicated Web Worker search index
  useEffect(() => {
    if (loading) return;
    if (typeof Worker === 'undefined') return;
    try {
      const worker = new Worker(new URL('../workers/searchWorker.ts', import.meta.url), { type: 'module' });
      workerRef.current = worker;
      worker.onmessage = (ev: MessageEvent<{ type: string; reqId?: number; results?: SearchDoc[] }>) => {
        if (ev.data.type === 'results' && ev.data.reqId !== undefined) {
          const cb = pendingQueriesRef.current.get(ev.data.reqId);
          pendingQueriesRef.current.delete(ev.data.reqId);
          cb?.(ev.data.results ?? []);
        }
      };
      const docs: SearchDoc[] = [
        ...data.sutras.map((s) => ({ id: `s-${s.id}`, kind: 'sutra' as const, title: `${s.id} · ${s.text}`, subtitle: s.gloss_hi, route: 'tools', refId: `sutra:${s.id}` })),
        ...data.dhatus.map((d) => ({ id: d.id, kind: 'dhatu' as const, title: `√${d.root} (${d.aupadeshik})`, subtitle: `${d.meaning_hi} / ${d.meaning_en}`, route: 'tools', refId: `dhatu:${d.root}` })),
        ...data.kosha.map((k, i) => ({ id: `k-${i}`, kind: 'kosha' as const, title: k.word, subtitle: `${k.meaning_hi} / ${k.meaning_en}`, route: 'tools', refId: `kosha:${k.word}` })),
        ...data.guides.map((g) => ({ id: g.id, kind: 'guide' as const, title: g.title_sa, subtitle: g.title_en, route: 'atlas', refId: g.id })),
        ...data.dialogues.map((d) => ({ id: d.id, kind: 'dialogue' as const, title: d.title_sa, subtitle: d.title_en, route: 'dialogues', refId: d.id })),
        ...data.thesisFrames.map((f) => ({ id: f.id, kind: 'thesis' as const, title: f.sa.slice(0, 64), subtitle: f.category, route: 'dialogues', refId: f.id })),
        ...data.tiers.map((t) => ({ id: t.id, kind: 'tier' as const, title: t.title_sa, subtitle: t.title_en, route: 'curriculum', refId: t.id })),
        ...data.monographs.map((m) => ({ id: m.id, kind: 'monograph' as const, title: m.title_sa, subtitle: m.title_en, route: 'library', refId: m.id })),
        ...allBooks.map((b) => ({ id: b.id, kind: 'book' as const, title: b.title, subtitle: b.author, route: 'library', refId: b.id })),
        ...allQuestions.slice(0, 400).map((q) => ({ id: q.id, kind: 'question' as const, title: q.stem.slice(0, 72), subtitle: `${q.domain} · ${q.type}`, route: 'drills', refId: q.id })),
        { id: 'tool-chandas', kind: 'tool', title: 'छन्दः-विश्लेषकः (Chandas Analyzer)', subtitle: 'Laghu-Guru & meter detector', route: 'tools', refId: 'chandas' },
        { id: 'tool-sandhi', kind: 'tool', title: 'सन्धि-प्रयोगशाला (Sandhi Lab)', subtitle: 'Joiner & Pāṇinian rules', route: 'tools', refId: 'sandhi' },
        { id: 'tool-lekhani', kind: 'tool', title: 'लेखनी (Authoring & Print Press)', subtitle: 'Offline Sanskrit editor', route: 'tools', refId: 'lekhani' },
        { id: 'tool-slides', kind: 'tool', title: 'प्रस्तुति-पटलम् (Lecture Slides)', subtitle: 'Seminar slide studio', route: 'tools', refId: 'slides' },
      ];
      worker.postMessage({ type: 'build', docs });
      return () => {
        worker.terminate();
        workerRef.current = null;
      };
    } catch {
      return undefined;
    }
  }, [loading, data, allBooks, allQuestions]);

  const searchWorker = useCallback((q: string): Promise<SearchDoc[]> => {
    const worker = workerRef.current;
    if (!worker) return Promise.resolve([]);
    return new Promise((resolve) => {
      const reqId = ++reqIdRef.current;
      pendingQueriesRef.current.set(reqId, resolve);
      worker.postMessage({ type: 'query', q, reqId });
    });
  }, []);

  const appendSearchDocs = useCallback((docs: SearchDoc[]) => {
    const worker = workerRef.current;
    if (!worker || !docs.length) return;
    worker.postMessage({ type: 'append', docs });
  }, []);

  const navigate = useCallback((r: NavRoute, param: string | null = null) => {
    setRoute(r);
    setRouteParam(param);
    window.scrollTo({ top: 0, behavior: 'smooth' });
  }, []);

  const openCitation = useCallback((c: Citation) => {
    setCitation(c);
    setCitationOpen(true);
  }, []);

  const closeCitation = useCallback(() => setCitationOpen(false), []);

  const addSRSCard = useCallback(async (deck: SRSCard['deck'], front: string, back: string, cit?: string, id?: string) => {
    const card = createSRSCard(id ?? `srs-${Date.now().toString(36)}-${Math.random().toString(36).slice(2, 5)}`, deck, front, back, cit);
    await vaultPut('srs', card);
    await refreshVault();
    toast(deck === 'mnemonics' ? 'Added to Mnemonic SM-2 Deck' : 'Added to Kaṇṭhapāṭha / SRS Deck');
  }, [refreshVault, toast]);

  const toggleLessonComplete = useCallback(async (lessonId: string) => {
    const done = completedLessons.includes(lessonId);
    await vaultPut('curriculumProgress', { id: lessonId, completed: !done, updatedAt: Date.now() });
    await refreshVault();
  }, [completedLessons, refreshVault]);

  const sendToLekhani = useCallback((text: string) => {
    setPendingLekhaniInsert(text);
    navigate('tools', 'lekhani');
  }, [navigate]);

  const consumeLekhaniInsert = useCallback(() => {
    const t = pendingLekhaniInsert;
    setPendingLekhaniInsert(null);
    return t;
  }, [pendingLekhaniInsert]);

  const launchExam = useCallback((title: string, questions: Question[], negMark = 0, opts?: LaunchExamOptions) => {
    setPendingExamPreset({ title, questions, negMark, ...opts });
    navigate('exam', 'run');
  }, [navigate]);

  const consumeExamPreset = useCallback(() => setPendingExamPreset(null), []);

  // Global keyboard shortcuts (Ctrl+K / /, C for Citation Drawer, Esc)
  useEffect(() => {
    const onKey = (e: KeyboardEvent) => {
      const tag = (e.target as HTMLElement | null)?.tagName;
      const typing = tag === 'INPUT' || tag === 'TEXTAREA' || tag === 'SELECT';
      if ((e.ctrlKey || e.metaKey) && e.key.toLowerCase() === 'k') {
        e.preventDefault();
        setQuickJumpOpen((v) => !v);
      } else if (!typing && e.key === '/') {
        e.preventDefault();
        setQuickJumpOpen(true);
      } else if (!typing && e.key.toLowerCase() === 'c') {
        setCitationOpen((v) => !v);
      } else if (e.key === 'Escape') {
        setQuickJumpOpen(false);
        setCitationOpen(false);
      }
    };
    window.addEventListener('keydown', onKey);
    return () => window.removeEventListener('keydown', onKey);
  }, []);

  const value: AppContextValue = {
    loading, error, data, customBooks, customQuestions, allQuestions, allBooks,
    prefs, updatePrefs, activeDiscipline, setDiscipline, route, routeParam, navigate,
    citation, citationOpen, openCitation, closeCitation,
    quickJumpOpen, setQuickJumpOpen, searchWorker, appendSearchDocs,
    audioText, playAudio: (t) => setAudioText(t), stopAudio: () => setAudioText(null),
    toast, toastMsg, srsCards, addSRSCard, refreshVault, mistakes, attempts,
    completedLessons, toggleLessonComplete,
    pendingLekhaniInsert, sendToLekhani, consumeLekhaniInsert,
    pendingExamPreset, launchExam, consumeExamPreset,
  };

  return <AppContext.Provider value={value}>{children}</AppContext.Provider>;
};

export function useApp(): AppContextValue {
  const ctx = useContext(AppContext);
  if (!ctx) throw new Error('useApp must be used inside AppProvider');
  return ctx;
}
