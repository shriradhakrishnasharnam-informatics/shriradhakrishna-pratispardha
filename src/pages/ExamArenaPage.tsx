/*
 * Shriradhakrishnasharnam Informatics — Shriradhakrishna Software Ecosystem
 * Copyright (C) 2026 Shriradhakrishnasharnam Informatics
 * Founder: B. R. Shriradhakrishnasharnam
 * SPDX-License-Identifier: AGPL-3.0-or-later
 */

import React, { useEffect, useMemo, useRef, useState } from 'react';
import { useApp } from '../app/AppContext';
import type { ExamAttempt, ExamSectionBlueprint, MistakeEntry, Question, SubjectId } from '../types/models';
import { scoreExam, scoreSectionedExam, type SectionScoreBreakdown } from '../utils/scoring';
import { renderScript } from '../utils/sanskrit/transliterate';
import { vaultDelete, vaultGet, vaultPut } from '../services/vault';
import { loadAllQuestionsForSubject, loadSubjectManifest, loadSubjectUnit } from '../services/subjectLoader';
import { MathText } from '../components/MathText';
import { Icon, type IconName } from '../components/Icons';

type QStatus = 'unvisited' | 'not-answered' | 'answered' | 'marked' | 'answered-marked';

interface SavedSession {
  id: string;
  title: string;
  preset: string;
  questionIds: string[];
  answers: Record<string, number>;
  marked: string[];
  visited: string[];
  negMark: number;
  remainingSec: number;
  startedAt: number;
}

const PRESETS = [
  { id: 'net-73-mini', label: 'UGC NET Code 73 (Traditional) · 50 Qs', count: 50, neg: 0, track: 'net-73', mins: 60 },
  { id: 'net-25-mini', label: 'UGC NET Code 25 (General) · 50 Qs', count: 50, neg: 0, track: 'net-25', mins: 60 },
  { id: 'ap-sanskrit', label: 'Assistant Professor Sanskrit · 40 Qs', count: 40, neg: 0.25, track: 'ap-sanskrit', mins: 45 },
  { id: 'tgt-pgt', label: 'BPSC TRE / TGT-PGT / STET · 40 Qs', count: 40, neg: 0, track: 'tgt-pgt', mins: 45 },
  { id: 'upsc-opt', label: 'UPSC CSE Sanskrit Optional · 30 Qs', count: 30, neg: 0.33, track: 'upsc-opt', mins: 35 },
  { id: 'full-sprint', label: 'Full Offline Mock (100 Qs)', count: 100, neg: 0.25, track: 'all', mins: 120 },
  { id: 'quick-15', label: 'Rapid Practice · 15 Qs', count: 15, neg: 0, track: 'all', mins: 15 },
];

interface BlueprintPreset {
  id: string;
  subject: SubjectId;
  icon: IconName;
  title: string;
  subtitle: string;
  mins: number;
  maxMarks: number;
  defaultApplyNeg: boolean;
  sections: ExamSectionBlueprint[];
}

const SCIENCE_BLUEPRINTS: BlueprintPreset[] = [
  {
    id: 'csir-physics-full',
    subject: 'physics',
    icon: 'atom',
    title: 'CSIR NET Physical Sciences Full Mock',
    subtitle: 'Part A (20, max 15) + Part B (25, max 20) + Part C (30, max 20)',
    mins: 180,
    maxMarks: 200,
    defaultApplyNeg: true,
    sections: [
      { name: 'Part A (Quant/Foundation)', totalQuestions: 20, maxAttempt: 15, marksPerCorrect: 2, negativePenalty: 0.5 },
      { name: 'Part B', examSectionFilter: ['Part B'], totalQuestions: 25, maxAttempt: 20, marksPerCorrect: 3.5, negativePenalty: 0.875 },
      { name: 'Part C', examSectionFilter: ['Part C'], totalQuestions: 30, maxAttempt: 20, marksPerCorrect: 5, negativePenalty: 1.25 },
    ],
  },
  {
    id: 'csir-botany-full',
    subject: 'botany',
    icon: 'leaf',
    title: 'CSIR-UGC NET Life Sciences (Botany) Full Mock',
    subtitle: 'Part A (20, max 15) + Part B (50, max 35) + Part C (75, max 25)',
    mins: 180,
    maxMarks: 200,
    defaultApplyNeg: true,
    sections: [
      { name: 'Part A (Aptitude/Bio-Stat)', totalQuestions: 20, maxAttempt: 15, marksPerCorrect: 2, negativePenalty: 0.5 },
      { name: 'Part B', examSectionFilter: ['Part B'], totalQuestions: 50, maxAttempt: 35, marksPerCorrect: 2, negativePenalty: 0.5 },
      { name: 'Part C', examSectionFilter: ['Part C'], totalQuestions: 75, maxAttempt: 25, marksPerCorrect: 4, negativePenalty: 1.0 },
    ],
  },
  {
    id: 'ap-botany-100',
    subject: 'botany',
    icon: 'leaf',
    title: 'UGC / State Asst. Prof. Botany Preset',
    subtitle: '100 Qs · 200 Marks · 120 Min',
    mins: 120,
    maxMarks: 200,
    defaultApplyNeg: false,
    sections: [
      { name: 'Botany Paper', totalQuestions: 100, maxAttempt: 100, marksPerCorrect: 2, negativePenalty: 0.5 },
    ],
  },
  {
    id: 'ugc-cs-full',
    subject: 'computer-science',
    icon: 'cpu',
    title: 'UGC NET Computer Science (Code 87) Full Mock',
    subtitle: 'Paper 1 (50 Qs / 100 M) + Paper 2 (100 Qs / 200 M) · 0 Neg default',
    mins: 180,
    maxMarks: 300,
    defaultApplyNeg: false,
    sections: [
      { name: 'Paper 1 (Reasoning/Logic Pool)', totalQuestions: 50, maxAttempt: 50, marksPerCorrect: 2, negativePenalty: 0.5 },
      { name: 'Paper 2 (CS Core)', examSectionFilter: ['Paper 2', 'Part B', 'Part C'], totalQuestions: 100, maxAttempt: 100, marksPerCorrect: 2, negativePenalty: 0.5 },
    ],
  },
];

function shuffle<T>(arr: T[]): T[] {
  const out = [...arr];
  for (let i = out.length - 1; i > 0; i -= 1) {
    const j = Math.floor(Math.random() * (i + 1));
    [out[i], out[j]] = [out[j], out[i]];
  }
  return out;
}

function isScienceQ(q: Question): boolean {
  return Boolean(q.subject && q.subject !== 'sanskrit');
}

export const ExamArenaPage: React.FC = () => {
  const {
    allQuestions,
    data,
    prefs,
    updatePrefs,
    openCitation,
    refreshVault,
    pendingExamPreset,
    consumeExamPreset,
    toast,
    navigate,
  } = useApp();

  const [mode, setMode] = useState<'lobby' | 'running' | 'result'>('lobby');
  const [examTitle, setExamTitle] = useState('');
  const [presetId, setPresetId] = useState('custom');
  const [questions, setQuestions] = useState<Question[]>([]);
  const [idx, setIdx] = useState(0);
  const [answers, setAnswers] = useState<Record<string, number>>({});
  const [marked, setMarked] = useState<Set<string>>(new Set());
  const [visited, setVisited] = useState<Set<string>>(new Set());
  const [negMark, setNegMark] = useState(0);
  const [remainingSec, setRemainingSec] = useState(1800);
  const [totalSec, setTotalSec] = useState(1800);
  const [paused, setPaused] = useState(false);
  const [result, setResult] = useState<ExamAttempt | null>(null);
  const [sectionBreakdowns, setSectionBreakdowns] = useState<SectionScoreBreakdown[] | null>(null);
  const [activeSections, setActiveSections] = useState<Array<{ blueprint: ExamSectionBlueprint; questions: Question[] }> | null>(null);
  const [activeSectionIdx, setActiveSectionIdx] = useState(0);
  const [applyNegFlag, setApplyNegFlag] = useState(true);
  const [csUseNegative, setCsUseNegative] = useState(false);
  const [launchingId, setLaunchingId] = useState<string | null>(null);
  const [resumeDraft, setResumeDraft] = useState<SavedSession | null>(null);

  // Custom builder state
  const [selDomain, setSelDomain] = useState('all');
  const [selCount, setSelCount] = useState(20);
  const [selNeg, setSelNeg] = useState(0);
  const [selMins, setSelMins] = useState(25);

  const timerRef = useRef<number | null>(null);

  // Load any auto-saved in-progress exam
  useEffect(() => {
    vaultGet<SavedSession>('inProgressExam', 'active').then((s) => {
      if (s && s.questionIds?.length) setResumeDraft(s);
    });
  }, []);

  // Consume exam preset launched from another page
  useEffect(() => {
    if (pendingExamPreset && pendingExamPreset.questions.length > 0) {
      const { title, questions: qs, negMark: nm, preset, durationSec, sections, applyNegative } = pendingExamPreset;
      consumeExamPreset();
      startSession(
        title,
        preset ?? 'launched',
        qs,
        nm,
        durationSec ?? Math.max(10, qs.length) * 60,
        sections ?? null,
        applyNegative ?? true,
      );
    }
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [pendingExamPreset]);

  const startSession = (
    title: string,
    preset: string,
    qs: Question[],
    nm: number,
    durationSec: number,
    sections: Array<{ blueprint: ExamSectionBlueprint; questions: Question[] }> | null = null,
    applyNeg = true,
  ) => {
    if (!qs.length) {
      toast('No questions available for this selection.');
      return;
    }
    setExamTitle(title);
    setPresetId(preset);
    setQuestions(qs);
    setActiveSections(sections);
    setActiveSectionIdx(0);
    setApplyNegFlag(applyNeg);
    setSectionBreakdowns(null);
    setIdx(0);
    setAnswers({});
    setMarked(new Set());
    setVisited(new Set([qs[0].id]));
    setNegMark(nm);
    setRemainingSec(durationSec);
    setTotalSec(durationSec);
    setPaused(false);
    setResult(null);
    setMode('running');
  };

  const launchPreset = (p: (typeof PRESETS)[number]) => {
    const pool = p.track === 'all' ? allQuestions : allQuestions.filter((q) => q.track.includes(p.track as Question['track'][number]));
    const source = pool.length >= 5 ? pool : allQuestions;
    const shuffled = shuffle(source).slice(0, Math.min(p.count, source.length));
    startSession(p.label, p.id, shuffled, p.neg, p.mins * 60, null, p.neg > 0);
  };

  const launchBlueprint = async (bp: BlueprintPreset) => {
    setLaunchingId(bp.id);
    try {
      const pool = await loadAllQuestionsForSubject(bp.subject);
      const used = new Set<string>();
      const sectioned: Array<{ blueprint: ExamSectionBlueprint; questions: Question[] }> = [];

      for (const sec of bp.sections) {
        let candidates = pool.filter((q) => !used.has(q.id));
        if (sec.examSectionFilter?.length) {
          const matched = candidates.filter((q) => q.exam_section && sec.examSectionFilter!.includes(q.exam_section));
          if (matched.length >= sec.totalQuestions) candidates = matched;
        } else if (sec.name.startsWith('Part A') || sec.name.startsWith('Paper 1')) {
          const foundation = candidates.filter((q) => q.difficulty <= 2);
          if (foundation.length >= sec.totalQuestions) candidates = foundation;
        }
        const picked = shuffle(candidates).slice(0, Math.min(sec.totalQuestions, candidates.length));
        picked.forEach((q) => used.add(q.id));
        sectioned.push({ blueprint: sec, questions: picked });
      }

      const flatQs = sectioned.flatMap((s) => s.questions);
      const useNeg = bp.subject === 'computer-science' ? csUseNegative : bp.defaultApplyNeg;
      startSession(
        bp.title,
        bp.id,
        flatQs,
        useNeg ? 0.25 : 0,
        bp.mins * 60,
        sectioned,
        useNeg,
      );
    } catch (e) {
      toast(e instanceof Error ? e.message : 'Failed to load mock pack');
    } finally {
      setLaunchingId(null);
    }
  };

  const launchScienceQuickDrill = async (subj: SubjectId, kind: 'unit25' | 'partc' | 'armatch' | 'rapid50') => {
    const key = `${subj}-${kind}`;
    setLaunchingId(key);
    try {
      const neg = subj === 'computer-science' ? (csUseNegative ? 0.25 : 0) : 0.25;
      const labelSubj = subj === 'physics' ? 'Physics' : subj === 'botany' ? 'Botany' : 'Computer Science';
      if (kind === 'unit25') {
        const manifest = await loadSubjectManifest(subj);
        const u = manifest.units[Math.floor(Math.random() * manifest.units.length)];
        const qs = await loadSubjectUnit(subj, u.file);
        startSession(`${labelSubj} · ${u.code} Quick Drill (25 Qs)`, key, shuffle(qs).slice(0, 25), neg, 30 * 60);
      } else {
        const pool = await loadAllQuestionsForSubject(subj);
        let filtered = pool;
        let title = `${labelSubj} · Rapid-Fire 50`;
        let count = 50;
        let mins = 45;
        if (kind === 'partc') {
          filtered = pool.filter((q) => q.exam_section === 'Part C' || q.difficulty >= 3);
          title = `${labelSubj} · Part-C / High-Difficulty Challenge`;
          count = 30;
          mins = 60;
        } else if (kind === 'armatch') {
          filtered = pool.filter((q) => ['assertion_reason', 'match_list', 'statements_ae'].includes(q.type));
          title = `${labelSubj} · Assertion-Reason & Match-List Drill`;
          count = 25;
          mins = 35;
        }
        const source = filtered.length >= 10 ? filtered : pool;
        startSession(title, key, shuffle(source).slice(0, Math.min(count, source.length)), neg, mins * 60);
      }
    } catch (e) {
      toast(e instanceof Error ? e.message : 'Unable to launch science drill');
    } finally {
      setLaunchingId(null);
    }
  };

  const launchCustom = () => {
    const pool = selDomain === 'all' ? allQuestions : allQuestions.filter((q) => q.domain === selDomain);
    const shuffled = shuffle(pool).slice(0, Math.min(selCount, pool.length));
    startSession(
      `Custom CBT · ${selDomain === 'all' ? 'All Domains' : selDomain}`,
      'custom',
      shuffled,
      selNeg,
      selMins * 60,
    );
  };

  const resumeSavedSession = () => {
    if (!resumeDraft) return;
    const map = new Map(allQuestions.map((q) => [q.id, q]));
    const qs = resumeDraft.questionIds.map((id) => map.get(id)).filter(Boolean) as Question[];
    if (!qs.length) {
      vaultDelete('inProgressExam', 'active');
      setResumeDraft(null);
      return;
    }
    setExamTitle(resumeDraft.title);
    setPresetId(resumeDraft.preset);
    setQuestions(qs);
    setIdx(0);
    setAnswers(resumeDraft.answers || {});
    setMarked(new Set(resumeDraft.marked || []));
    setVisited(new Set(resumeDraft.visited || [qs[0].id]));
    setNegMark(resumeDraft.negMark || 0);
    setRemainingSec(resumeDraft.remainingSec || 600);
    setTotalSec(Math.max(resumeDraft.remainingSec || 600, qs.length * 60));
    setPaused(false);
    setResult(null);
    setMode('running');
  };

  // Auto-save in-progress CBT state
  useEffect(() => {
    if (mode !== 'running' || !questions.length) return;
    const snap: SavedSession = {
      id: 'active',
      title: examTitle,
      preset: presetId,
      questionIds: questions.map((q) => q.id),
      answers,
      marked: Array.from(marked),
      visited: Array.from(visited),
      negMark,
      remainingSec,
      startedAt: Date.now(),
    };
    vaultPut('inProgressExam', snap).catch(() => {});
  }, [mode, questions, answers, marked, visited, remainingSec, examTitle, presetId, negMark]);

  const sectionRanges = useMemo(() => {
    if (!activeSections) return null;
    let cursor = 0;
    return activeSections.map((sec) => {
      const start = cursor;
      cursor += sec.questions.length;
      return { name: sec.blueprint.name, maxAttempt: sec.blueprint.maxAttempt, marksPerCorrect: sec.blueprint.marksPerCorrect, negativePenalty: applyNegFlag ? sec.blueprint.negativePenalty : 0, start, end: cursor };
    });
  }, [activeSections, applyNegFlag]);

  const submitExam = async () => {
    if (timerRef.current) window.clearInterval(timerRef.current);
    let attempt: ExamAttempt;
    if (activeSections && activeSections.length > 0) {
      const scored = scoreSectionedExam(activeSections, answers, {
        title: examTitle,
        preset: presetId,
        timeSec: Math.max(1, totalSec - remainingSec),
        applyNegative: applyNegFlag,
      });
      setSectionBreakdowns(scored.sections);
      const { sections: _ignored, ...rest } = scored;
      attempt = rest;
    } else {
      setSectionBreakdowns(null);
      attempt = scoreExam(questions, answers, {
        marksPerCorrect: 2,
        negativeMark: negMark,
        title: examTitle,
        preset: presetId,
        timeSec: Math.max(1, totalSec - remainingSec),
      });
    }
    await vaultPut('attempts', attempt);
    await vaultDelete('inProgressExam', 'active');
    setResumeDraft(null);
    // Record wrong answers into Mistake Notebook (त्रुटि-पुस्तिका)
    const wrongSet = new Set(attempt.wrongIds);
    for (const q of questions) {
      const sel = answers[q.id];
      if (wrongSet.has(q.id) && sel !== undefined && sel >= 0) {
        const entry: MistakeEntry = {
          id: `mk-${q.id}`,
          questionId: q.id,
          stem: q.stem,
          domain: q.domain,
          selectedIndex: sel,
          correctIndex: q.correct_index,
          tag: 'सूत्र-भ्रम',
          note: q.exam_trap_note ?? q.explanation.slice(0, 120),
          timestamp: Date.now(),
        };
        await vaultPut('mistakes', entry);
      }
    }
    await refreshVault();
    setResult(attempt);
    setMode('result');
    toast('Exam submitted & saved to Personal Vault');
  };

  // Countdown timer
  useEffect(() => {
    if (mode !== 'running' || paused) return;
    timerRef.current = window.setInterval(() => {
      setRemainingSec((prev) => {
        if (prev <= 1) {
          submitExam();
          return 0;
        }
        return prev - 1;
      });
    }, 1000);
    return () => {
      if (timerRef.current) window.clearInterval(timerRef.current);
    };
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [mode, paused, questions]);

  const currentQ = questions[idx];

  const jumpTo = (nextIdx: number) => {
    if (nextIdx < 0 || nextIdx >= questions.length) return;
    setIdx(nextIdx);
    setVisited((prev) => new Set(prev).add(questions[nextIdx].id));
    if (sectionRanges) {
      const sIdx = sectionRanges.findIndex((r) => nextIdx >= r.start && nextIdx < r.end);
      if (sIdx !== -1) setActiveSectionIdx(sIdx);
    }
  };

  // Keyboard shortcuts during live CBT: 1-4 options, N/P nav, M mark
  useEffect(() => {
    if (mode !== 'running' || !currentQ) return;
    const onKey = (e: KeyboardEvent) => {
      const tag = (e.target as HTMLElement | null)?.tagName;
      if (tag === 'INPUT' || tag === 'TEXTAREA' || tag === 'SELECT') return;
      if (['1', '2', '3', '4'].includes(e.key)) {
        const opt = Number(e.key) - 1;
        if (opt < currentQ.options.length) {
          setAnswers((prev) => ({ ...prev, [currentQ.id]: opt }));
        }
      } else if (e.key.toLowerCase() === 'n') {
        jumpTo(idx + 1);
      } else if (e.key.toLowerCase() === 'p') {
        jumpTo(idx - 1);
      } else if (e.key.toLowerCase() === 'm') {
        setMarked((prev) => {
          const next = new Set(prev);
          if (next.has(currentQ.id)) next.delete(currentQ.id);
          else next.add(currentQ.id);
          return next;
        });
      }
    };
    window.addEventListener('keydown', onKey);
    return () => window.removeEventListener('keydown', onKey);
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [mode, currentQ, idx]);

  const statusOf = (q: Question): QStatus => {
    const hasAns = answers[q.id] !== undefined && answers[q.id] >= 0;
    const isMk = marked.has(q.id);
    if (hasAns && isMk) return 'answered-marked';
    if (isMk) return 'marked';
    if (hasAns) return 'answered';
    if (visited.has(q.id)) return 'not-answered';
    return 'unvisited';
  };

  const counts = useMemo(() => {
    const c = { answered: 0, 'not-answered': 0, marked: 0, 'answered-marked': 0, unvisited: 0 };
    questions.forEach((q) => { c[statusOf(q)]++; });
    return c;
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [questions, answers, marked, visited]);

  const fmtClock = (s: number) => {
    const hh = Math.floor(s / 3600);
    const mm = Math.floor((s % 3600) / 60);
    const ss = s % 60;
    return hh > 0
      ? `${hh}:${String(mm).padStart(2, '0')}:${String(ss).padStart(2, '0')}`
      : `${String(mm).padStart(2, '0')}:${String(ss).padStart(2, '0')}`;
  };

  const displayStem = (q: Question) => {
    if (isScienceQ(q)) {
      if (prefs.studyLang === 'hi' && q.language_variants?.hi?.stem) return q.language_variants.hi.stem;
      if (prefs.studyLang === 'en+hi' && q.language_variants?.hi?.stem) {
        return `${q.stem}\n(${q.language_variants.hi.stem})`;
      }
      return q.stem;
    }
    const modeLang = prefs.studyLang;
    const sa = renderScript(q.stem, prefs.script, prefs.stripVedicAccents);
    if (modeLang === 'hi' && q.language_variants?.hi?.stem) return q.language_variants.hi.stem;
    if (modeLang === 'en' && q.language_variants?.en?.stem) return q.language_variants.en.stem;
    if (modeLang === 'sa+hi' && q.language_variants?.hi?.stem && q.language_variants.hi.stem !== q.stem) {
      return `${sa}\n(${q.language_variants.hi.stem})`;
    }
    if (modeLang === 'en+hi' && q.language_variants?.en?.stem) {
      return `${q.language_variants.en.stem}\n(${sa})`;
    }
    return sa;
  };

  if (mode === 'lobby') {
    return (
      <div className="stack">
        <div className="hero-banner row-between">
          <div>
            <h2>CBT परीक्षा-क्षेत्रम् · Exam Arena</h2>
            <p className="muted">
              Full national-exam simulator with auto-save, bilingual toggle, negative marking, keyboard shortcuts (1–4, N/P, M), and grayscale-safe palette shapes.
            </p>
          </div>
          <span className="chip chip-soft">{allQuestions.length} offline questions</span>
        </div>

        {resumeDraft && (
          <div className="card row-between" style={{ borderColor: 'var(--accent)' }}>
            <div>
              <strong>Unfinished Exam Saved: {resumeDraft.title}</strong>
              <div className="muted" style={{ fontSize: '0.84rem' }}>
                {Object.keys(resumeDraft.answers || {}).length}/{resumeDraft.questionIds.length} answered · {fmtClock(resumeDraft.remainingSec)} left
              </div>
            </div>
            <div className="row">
              <button type="button" className="btn btn-primary" onClick={resumeSavedSession}>Resume CBT</button>
              <button type="button" className="btn btn-sm" onClick={() => { vaultDelete('inProgressExam', 'active'); setResumeDraft(null); }}>Discard</button>
            </div>
          </div>
        )}

        {/* CSIR-UGC NET & UGC NET Code 87 Official Blueprints */}
        <div className="card stack">
          <div className="row-between">
            <div>
              <h3 style={{ display: 'flex', alignItems: 'center', gap: '0.45rem' }}>
                <Icon name="subjects" size={20} style={prefs.iconStyle} />
                CSIR-UGC NET &amp; Code 87 Blueprint Mocks (15,000 Qs)
              </h3>
              <p className="muted" style={{ fontSize: '0.84rem' }}>
                Authentic per-part attempt caps &amp; negative marking rules. Required unit shards lazy-load into IndexedDB on launch.
              </p>
            </div>
            <label className="chip" style={{ cursor: 'pointer' }}>
              <input
                type="checkbox"
                checked={csUseNegative}
                onChange={(e) => setCsUseNegative(e.target.checked)}
              />
              <span>CS -1/4 Practice Neg</span>
            </label>
          </div>
          <div className="grid-2">
            {SCIENCE_BLUEPRINTS.map((bp) => (
              <div key={bp.id} className="card-soft stack-sm" style={{ border: '1.5px solid var(--border)' }}>
                <div className="row-between">
                  <span className="chip chip-secondary">
                    <Icon name={bp.icon} size={14} style={prefs.iconStyle} />
                    {bp.mins} min · {bp.maxMarks} marks
                  </span>
                  <span className="muted" style={{ fontSize: '0.76rem' }}>
                    {bp.subject === 'computer-science' ? (csUseNegative ? '-0.5 / Q' : 'No neg') : bp.defaultApplyNeg ? 'CSIR -25%' : 'No neg'}
                  </span>
                </div>
                <strong style={{ fontSize: '1rem' }}>{bp.title}</strong>
                <span className="muted" style={{ fontSize: '0.8rem' }}>{bp.subtitle}</span>
                <button
                  type="button"
                  className="btn btn-sm btn-primary"
                  style={{ alignSelf: 'flex-start' }}
                  disabled={launchingId !== null}
                  onClick={() => launchBlueprint(bp)}
                >
                  {launchingId === bp.id ? 'Loading shards…' : 'Start Full Mock →'}
                </button>
              </div>
            ))}
          </div>
          <div className="row" style={{ flexWrap: 'wrap', gap: '0.45rem' }}>
            {(['physics', 'botany', 'computer-science'] as SubjectId[]).map((subj) => {
              const sLabel = subj === 'physics' ? 'Physics' : subj === 'botany' ? 'Botany' : 'CS';
              return (
                <React.Fragment key={subj}>
                  <button type="button" className="btn btn-sm" disabled={launchingId !== null} onClick={() => launchScienceQuickDrill(subj, 'unit25')}>
                    {sLabel}: Unit-Wise 25
                  </button>
                  <button type="button" className="btn btn-sm" disabled={launchingId !== null} onClick={() => launchScienceQuickDrill(subj, 'partc')}>
                    {sLabel}: Part-C Challenge
                  </button>
                  <button type="button" className="btn btn-sm" disabled={launchingId !== null} onClick={() => launchScienceQuickDrill(subj, 'armatch')}>
                    {sLabel}: AR &amp; Match-List
                  </button>
                </React.Fragment>
              );
            })}
          </div>
        </div>

        <h3 style={{ marginTop: '0.35rem' }}>Sanskrit Exam Presets</h3>
        <div className="grid-3">
          {PRESETS.map((p) => (
            <div key={p.id} className="card card-interactive stack-sm" onClick={() => launchPreset(p)}>
              <div className="row-between">
                <span className="chip chip-soft">{p.mins} min</span>
                <span className="muted" style={{ fontSize: '0.78rem' }}>{p.neg > 0 ? `-${p.neg}× neg` : 'No neg'}</span>
              </div>
              <h3 style={{ fontSize: '1.02rem' }}>{p.label}</h3>
              <button type="button" className="btn btn-sm btn-primary" style={{ alignSelf: 'flex-start' }}>Start Simulation →</button>
            </div>
          ))}
        </div>

        <div className="card stack">
          <h3>Custom Mock Builder (Sanskrit Bank)</h3>
          <div className="grid-4">
            <label className="stack-sm">
              <span className="muted" style={{ fontSize: '0.82rem' }}>Domain</span>
              <select className="select" value={selDomain} onChange={(e) => setSelDomain(e.target.value)}>
                <option value="all">All Domains ({allQuestions.length})</option>
                {data.domains.map((d) => (
                  <option key={d.id} value={d.id}>{d.title_sa} ({allQuestions.filter((q) => q.domain === d.id).length})</option>
                ))}
              </select>
            </label>
            <label className="stack-sm">
              <span className="muted" style={{ fontSize: '0.82rem' }}>Questions</span>
              <select className="select" value={selCount} onChange={(e) => setSelCount(Number(e.target.value))}>
                {[10, 15, 20, 30, 50, 100].map((n) => <option key={n} value={n}>{n} Qs</option>)}
              </select>
            </label>
            <label className="stack-sm">
              <span className="muted" style={{ fontSize: '0.82rem' }}>Negative Marking</span>
              <select className="select" value={selNeg} onChange={(e) => setSelNeg(Number(e.target.value))}>
                <option value={0}>None (0 — NET)</option>
                <option value={0.25}>-1/4 (0.25×)</option>
                <option value={0.33}>-1/3 (0.33×)</option>
                <option value={0.5}>-1/2 (0.50×)</option>
              </select>
            </label>
            <label className="stack-sm">
              <span className="muted" style={{ fontSize: '0.82rem' }}>Duration (mins)</span>
              <input className="input" type="number" min={5} max={180} value={selMins} onChange={(e) => setSelMins(Number(e.target.value) || 20)} />
            </label>
          </div>
          <div>
            <button type="button" className="btn btn-primary" onClick={launchCustom}>Launch Custom CBT →</button>
          </div>
        </div>
      </div>
    );
  }

  if (mode === 'result' && result) {
    const pct = result.maxScore > 0 ? Math.round((result.score / result.maxScore) * 100) : 0;
    return (
      <div className="stack">
        <div className="card stack">
          <div className="row-between">
            <div>
              <h2>{result.title} — {prefs.lang === 'hi' ? 'श्रीराधाकृष्ण परिणाम' : prefs.lang === 'sa' ? 'श्रीराधाकृष्ण-परिणामः' : 'Shriradhakrishna · Report'}</h2>
              <p className="muted">Time used: {fmtClock(result.timeSec)} · Negative mark: {result.negMark}×</p>
            </div>
            <div className="row no-print">
              <button type="button" className="btn btn-sm" onClick={() => window.print()}>Print Report</button>
              <button type="button" className="btn btn-sm" onClick={() => navigate('vault')}>Open Vault</button>
              <button type="button" className="btn btn-primary btn-sm" onClick={() => setMode('lobby')}>New Exam</button>
            </div>
          </div>
          <div className="grid-4">
            <div className="card-soft"><strong>{result.score} / {result.maxScore}</strong><div className="muted" style={{ fontSize: '0.8rem' }}>Score ({pct}%)</div></div>
            <div className="card-soft"><strong>{result.correct}</strong><div className="muted" style={{ fontSize: '0.8rem' }}>Correct</div></div>
            <div className="card-soft"><strong>{result.wrong}</strong><div className="muted" style={{ fontSize: '0.8rem' }}>Wrong (saved to त्रुटि-पुस्तिका)</div></div>
            <div className="card-soft"><strong>{result.total - result.answered}</strong><div className="muted" style={{ fontSize: '0.8rem' }}>Unanswered</div></div>
          </div>
        </div>

        {sectionBreakdowns && sectionBreakdowns.length > 0 && (
          <div className="card stack">
            <h3>Section-Wise Scoring (Per-Part Attempt Caps)</h3>
            <div className="table-scroll">
              <table className="data-table">
                <thead>
                  <tr>
                    <th>Section</th>
                    <th>Total</th>
                    <th>Max Attempt</th>
                    <th>Attempted</th>
                    <th>Evaluated</th>
                    <th>Ignored Over-Cap</th>
                    <th>Correct / Wrong</th>
                    <th>Score / Max</th>
                  </tr>
                </thead>
                <tbody>
                  {sectionBreakdowns.map((sb) => (
                    <tr key={sb.section}>
                      <td><strong>{sb.section}</strong></td>
                      <td>{sb.totalQuestions}</td>
                      <td>{sb.maxAttempt}</td>
                      <td>{sb.attempted}</td>
                      <td>{sb.evaluated}</td>
                      <td>{sb.ignoredOverCap > 0 ? `${sb.ignoredOverCap}` : '0'}</td>
                      <td>{sb.correct} / {sb.wrong}</td>
                      <td><strong>{sb.score} / {sb.maxScore}</strong></td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </div>
        )}

        <div className="card stack">
          <h3>Domain Breakdown</h3>
          <div className="table-scroll">
            <table className="data-table">
              <thead><tr><th>Domain</th><th>Correct</th><th>Total</th><th>Accuracy</th></tr></thead>
              <tbody>
                {Object.entries(result.byDomain).map(([dom, stats]) => (
                  <tr key={dom}>
                    <td>{dom}</td>
                    <td>{stats.correct}</td>
                    <td>{stats.total}</td>
                    <td>{Math.round((stats.correct / Math.max(1, stats.total)) * 100)}%</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>

        <div className="card stack">
          <h3>Detailed Solutions &amp; Citations</h3>
          {questions.map((q, i) => {
            const sel = answers[q.id];
            const ok = sel === q.correct_index;
            const sci = isScienceQ(q);
            return (
              <div key={q.id} className="card-soft stack-sm" style={{ borderLeft: `4px solid ${ok ? 'var(--ok)' : sel !== undefined ? 'var(--err)' : 'var(--border)'}` }}>
                <div className="row-between">
                  <strong>Q{i + 1}. {q.exam_section ? `${q.exam_section} · ` : ''}{q.type} · {q.domain}</strong>
                  <div className="row">
                    {q.key_flag && <span className="pyq-flag-pill">! Key Caveat</span>}
                    <span className={`chip ${ok ? 'chip-secondary' : 'chip-soft'}`}>
                      {ok
                        ? (prefs.lang === 'hi' ? '✓ जय श्रीराधाकृष्ण! सही' : prefs.lang === 'sa' ? '✓ जय श्रीराधाकृष्णः! सम्यक्' : '✓ Jai Shriradhakrishna! Correct')
                        : sel !== undefined
                          ? (prefs.lang === 'hi' ? '✗ श्रीराधाकृष्ण — गलत' : prefs.lang === 'sa' ? '✗ श्रीराधाकृष्णः — असमीचीनम्' : '✗ Shriradhakrishna — Wrong')
                          : (prefs.lang === 'hi' ? 'श्रीराधाकृष्ण · अनुत्तरित' : prefs.lang === 'sa' ? 'श्रीराधाकृष्णः · अनुत्तरितम्' : 'Shriradhakrishna · Skipped')}
                    </span>
                  </div>
                </div>
                <div className="serif-verse">
                  {sci ? <MathText text={q.stem} /> : renderScript(q.stem, prefs.script, prefs.stripVedicAccents)}
                </div>
                <div style={{ fontSize: '0.88rem' }}>
                  <strong>Correct:</strong> {sci ? <MathText text={q.options[q.correct_index]} /> : q.options[q.correct_index]}
                  {sel !== undefined && sel !== q.correct_index && (
                    <> · <span className="muted">Your choice: {sci ? <MathText text={q.options[sel]} /> : q.options[sel]}</span></>
                  )}
                </div>
                {sci ? (
                  <MathText as="p" text={q.explanation} className="ink-2" style={{ fontSize: '0.86rem', whiteSpace: 'pre-wrap' }} />
                ) : (
                  <p className="ink-2" style={{ fontSize: '0.86rem', whiteSpace: 'pre-wrap' }}>{q.explanation}</p>
                )}
                {q.formula_or_key_fact && (
                  <div className="card" style={{ padding: '0.55rem 0.75rem', fontSize: '0.85rem' }}>
                    <strong>Key Fact / Formula: </strong><MathText text={q.formula_or_key_fact} />
                  </div>
                )}
                {q.other_options && (
                  <div className="pyq-callout pyq-callout-other">
                    <div className="pyq-callout-title">Other Options Explained</div>
                    <p style={{ whiteSpace: 'pre-wrap' }}>{q.other_options}</p>
                  </div>
                )}
                {q.mnemonic && (
                  <div className="pyq-callout pyq-callout-mnem">
                    <div className="pyq-callout-title">Mnemonic &amp; Shortcut</div>
                    {sci ? <MathText as="p" text={q.mnemonic} /> : <p style={{ whiteSpace: 'pre-wrap' }}>{q.mnemonic}</p>}
                  </div>
                )}
                {q.exam_trap_note && (
                  <div className="muted" style={{ fontSize: '0.8rem' }}>
                    <strong>Exam Trap:</strong> <MathText text={q.exam_trap_note} />
                  </div>
                )}
                <div>
                  <button type="button" className="btn btn-sm" onClick={() => openCitation(q.citation)}>
                    प्रमाणम्: {q.citation.work_title} {q.citation.locus}
                  </button>
                </div>
              </div>
            );
          })}
        </div>
      </div>
    );
  }

  // Running live CBT interface
  const activeRange = sectionRanges ? sectionRanges[activeSectionIdx] : null;
  const activeRangeAttempted = activeRange
    ? questions.slice(activeRange.start, activeRange.end).filter((q) => answers[q.id] !== undefined && answers[q.id] >= 0).length
    : 0;
  const curIsScience = currentQ ? isScienceQ(currentQ) : false;

  return (
    <div className="stack">
      <div className="card stack-sm" style={{ padding: '0.75rem 1rem' }}>
        <div className="row-between">
          <div>
            <strong>{examTitle}</strong>
            <div className="muted" style={{ fontSize: '0.78rem' }}>
              Q {idx + 1} / {questions.length} · Keys: 1–4 select · N/P move · M mark
            </div>
          </div>
          <div className="row">
            <select
              className="select"
              style={{ width: 'auto', minHeight: 36, padding: '0.2rem 0.5rem' }}
              value={prefs.studyLang}
              onChange={(e) => updatePrefs({ studyLang: e.target.value as typeof prefs.studyLang })}
              aria-label="Exam Language"
            >
              <option value="sa+hi">संस्कृतम् + हिन्दी</option>
              <option value="en+hi">English + हिन्दी</option>
              <option value="sa">संस्कृतम्</option>
              <option value="hi">हिन्दी</option>
              <option value="en">English</option>
            </select>
            <span className="chip chip-accent mono" style={{ fontSize: '0.95rem' }}>{fmtClock(remainingSec)}</span>
            <button type="button" className="btn btn-sm" onClick={() => setPaused((v) => !v)}>{paused ? 'Resume' : 'Pause'}</button>
            <button type="button" className="btn btn-sm btn-primary" onClick={submitExam}>Submit</button>
          </div>
        </div>

        {sectionRanges && (
          <div className="srk-section-bar">
            {sectionRanges.map((sec, sIdx) => {
              const secAns = questions.slice(sec.start, sec.end).filter((q) => answers[q.id] !== undefined && answers[q.id] >= 0).length;
              const overCap = secAns > sec.maxAttempt;
              return (
                <button
                  key={sec.name}
                  type="button"
                  className={`chip ${activeSectionIdx === sIdx ? 'active' : ''}`}
                  style={overCap ? { borderColor: 'var(--warn)', borderWidth: 2 } : undefined}
                  onClick={() => {
                    setActiveSectionIdx(sIdx);
                    jumpTo(sec.start);
                  }}
                >
                  <span>{sec.name}</span>
                  <span className="mono" style={{ fontSize: '0.75rem' }}>
                    {secAns}/{sec.maxAttempt}
                  </span>
                </button>
              );
            })}
            {activeRange && activeRangeAttempted > activeRange.maxAttempt && (
              <span className="pyq-flag-pill">
                Over cap — first {activeRange.maxAttempt} evaluated per CSIR rules
              </span>
            )}
          </div>
        )}
      </div>

      {paused ? (
        <div className="card stack" style={{ alignItems: 'center', padding: '3rem 1rem' }}>
          <h3>Exam Paused</h3>
          <button type="button" className="btn btn-primary" onClick={() => setPaused(false)}>Resume Timer</button>
        </div>
      ) : currentQ ? (
        <div className="split-lab">
          <div className="card stack">
            <div className="row-between">
              <span className="chip chip-soft">
                Q{idx + 1} · {currentQ.exam_section ? `${currentQ.exam_section} · ` : ''}{currentQ.type} · {currentQ.domain}
              </span>
              <span className="muted" style={{ fontSize: '0.8rem' }}>Difficulty {currentQ.difficulty}/4</span>
            </div>

            {currentQ.passage_text && (
              <div className="card-soft serif-verse" style={{ fontSize: '0.95rem', maxHeight: 240, overflowY: 'auto' }}>
                {curIsScience ? <MathText text={currentQ.passage_text} /> : renderScript(currentQ.passage_text, prefs.script, prefs.stripVedicAccents)}
              </div>
            )}

            <div className="serif-verse" style={{ whiteSpace: 'pre-wrap' }}>
              {curIsScience ? <MathText text={displayStem(currentQ)} /> : displayStem(currentQ)}
            </div>

            {currentQ.list_a && currentQ.list_b && (
              <div className="table-scroll">
                <table className="data-table">
                  <thead><tr><th>List A (सूची-I)</th><th>List B (सूची-II)</th></tr></thead>
                  <tbody>
                    {currentQ.list_a.map((a, i) => (
                      <tr key={i}>
                        <td>{curIsScience ? <MathText text={a} /> : a}</td>
                        <td>{curIsScience ? <MathText text={currentQ.list_b?.[i] ?? ''} /> : (currentQ.list_b?.[i] ?? '')}</td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            )}

            {currentQ.statements && (
              <div className="card-soft stack-sm">
                {currentQ.statements.map((st, i) => (
                  <div key={i}>{curIsScience ? <MathText text={st} /> : st}</div>
                ))}
              </div>
            )}

            <div className="stack-sm">
              {currentQ.options.map((opt, oi) => {
                const picked = answers[currentQ.id] === oi;
                return (
                  <button
                    key={oi}
                    type="button"
                    className={`btn ${picked ? 'btn-primary' : ''}`}
                    style={{ justifyContent: 'flex-start', textAlign: 'left', borderRadius: 'var(--radius-md)', minHeight: 50 }}
                    onClick={() => setAnswers((prev) => ({ ...prev, [currentQ.id]: oi }))}
                  >
                    <strong className="mono">{oi + 1}.</strong>{' '}
                    {curIsScience ? <MathText text={opt} /> : renderScript(opt, prefs.script, prefs.stripVedicAccents)}
                  </button>
                );
              })}
            </div>

            <div className="row-between" style={{ paddingTop: '0.5rem' }}>
              <div className="row">
                <button type="button" className="btn btn-sm" onClick={() => setAnswers((p) => { const n = { ...p }; delete n[currentQ.id]; return n; })}>Clear Response</button>
                <button
                  type="button"
                  className={`chip ${marked.has(currentQ.id) ? 'active' : ''}`}
                  onClick={() => setMarked((prev) => {
                    const n = new Set(prev);
                    if (n.has(currentQ.id)) n.delete(currentQ.id);
                    else n.add(currentQ.id);
                    return n;
                  })}
                >
                  {marked.has(currentQ.id) ? '★ Marked' : '☆ Mark for Review'}
                </button>
              </div>
              <div className="row">
                <button type="button" className="btn btn-sm" disabled={idx === 0} onClick={() => jumpTo(idx - 1)}>← Prev</button>
                <button type="button" className="btn btn-sm btn-primary" disabled={idx === questions.length - 1} onClick={() => jumpTo(idx + 1)}>Save &amp; Next →</button>
              </div>
            </div>
          </div>

          <div className="card stack">
            <h3>{activeRange ? `Palette · ${activeRange.name}` : 'Question Palette'}</h3>
            <div className="row" style={{ fontSize: '0.78rem' }}>
              <span className="chip">● Answered: {counts.answered}</span>
              <span className="chip">■ Not Ans: {counts['not-answered']}</span>
              <span className="chip">◌ Marked: {counts.marked + counts['answered-marked']}</span>
              <span className="chip">□ Unvisited: {counts.unvisited}</span>
            </div>
            <div className="palette-grid">
              {(activeRange ? questions.slice(activeRange.start, activeRange.end) : questions).map((q, localIdx) => {
                const qi = activeRange ? activeRange.start + localIdx : localIdx;
                return (
                  <button
                    key={q.id}
                    type="button"
                    className={`pal-btn ${statusOf(q)} ${qi === idx ? 'current' : ''}`}
                    onClick={() => jumpTo(qi)}
                  >
                    {qi + 1}
                  </button>
                );
              })}
            </div>
          </div>
        </div>
      ) : null}
    </div>
  );
};
