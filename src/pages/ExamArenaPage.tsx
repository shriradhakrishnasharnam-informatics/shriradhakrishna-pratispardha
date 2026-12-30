/*
 * Shriradhakrishnasharnam Informatics — Shriradhakrishna Software Ecosystem
 * Copyright (C) 2026 Shriradhakrishnasharnam Informatics
 * Founder: B. R. Shriradhakrishnasharnam
 * SPDX-License-Identifier: AGPL-3.0-or-later
 */

import React, { useEffect, useMemo, useRef, useState } from 'react';
import { useApp } from '../app/AppContext';
import type { ExamAttempt, MistakeEntry, Question } from '../types/models';
import { scoreExam } from '../utils/scoring';
import { renderScript } from '../utils/sanskrit/transliterate';
import { vaultDelete, vaultGet, vaultPut } from '../services/vault';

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
      const { title, questions: qs, negMark: nm } = pendingExamPreset;
      consumeExamPreset();
      startSession(title, 'launched', qs, nm, Math.max(10, qs.length) * 60);
    }
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [pendingExamPreset]);

  const startSession = (title: string, preset: string, qs: Question[], nm: number, durationSec: number) => {
    if (!qs.length) {
      toast('No questions available for this selection.');
      return;
    }
    setExamTitle(title);
    setPresetId(preset);
    setQuestions(qs);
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
    const shuffled = [...source].sort(() => Math.random() - 0.5).slice(0, Math.min(p.count, source.length));
    startSession(p.label, p.id, shuffled, p.neg, p.mins * 60);
  };

  const launchCustom = () => {
    const pool = selDomain === 'all' ? allQuestions : allQuestions.filter((q) => q.domain === selDomain);
    const shuffled = [...pool].sort(() => Math.random() - 0.5).slice(0, Math.min(selCount, pool.length));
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

  const submitExam = async () => {
    if (timerRef.current) window.clearInterval(timerRef.current);
    const attempt = scoreExam(questions, answers, {
      marksPerCorrect: 2,
      negativeMark: negMark,
      title: examTitle,
      preset: presetId,
      timeSec: Math.max(1, totalSec - remainingSec),
    });
    await vaultPut('attempts', attempt);
    await vaultDelete('inProgressExam', 'active');
    setResumeDraft(null);
    // Record wrong answers into Mistake Notebook (त्रुटि-पुस्तिका)
    for (const q of questions) {
      const sel = answers[q.id];
      if (sel !== undefined && sel >= 0 && sel !== q.correct_index) {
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
          <h3>Custom Mock Builder</h3>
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
          <h3>Detailed Solutions & Citations</h3>
          {questions.map((q, i) => {
            const sel = answers[q.id];
            const ok = sel === q.correct_index;
            return (
              <div key={q.id} className="card-soft stack-sm" style={{ borderLeft: `4px solid ${ok ? 'var(--ok)' : sel !== undefined ? 'var(--err)' : 'var(--border)'}` }}>
                <div className="row-between">
                  <strong>Q{i + 1}. {q.type} · {q.domain}</strong>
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
                <div className="serif-verse">{renderScript(q.stem, prefs.script, prefs.stripVedicAccents)}</div>
                <div style={{ fontSize: '0.88rem' }}>
                  <strong>Correct:</strong> {q.options[q.correct_index]}
                  {sel !== undefined && sel !== q.correct_index && <> · <span className="muted">Your choice: {q.options[sel]}</span></>}
                </div>
                <p className="ink-2" style={{ fontSize: '0.86rem', whiteSpace: 'pre-wrap' }}>{q.explanation}</p>
                {q.other_options && (
                  <div className="pyq-callout pyq-callout-other">
                    <div className="pyq-callout-title">Other Options Explained</div>
                    <p style={{ whiteSpace: 'pre-wrap' }}>{q.other_options}</p>
                  </div>
                )}
                {q.mnemonic && (
                  <div className="pyq-callout pyq-callout-mnem">
                    <div className="pyq-callout-title">Mnemonic &amp; Shortcut</div>
                    <p style={{ whiteSpace: 'pre-wrap' }}>{q.mnemonic}</p>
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
  return (
    <div className="stack">
      <div className="card row-between" style={{ padding: '0.75rem 1rem' }}>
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

      {paused ? (
        <div className="card stack" style={{ alignItems: 'center', padding: '3rem 1rem' }}>
          <h3>Exam Paused</h3>
          <button type="button" className="btn btn-primary" onClick={() => setPaused(false)}>Resume Timer</button>
        </div>
      ) : currentQ ? (
        <div className="split-lab">
          <div className="card stack">
            <div className="row-between">
              <span className="chip chip-soft">Q{idx + 1} · {currentQ.type} · {currentQ.domain}</span>
              <span className="muted" style={{ fontSize: '0.8rem' }}>Difficulty {currentQ.difficulty}/4</span>
            </div>

            {currentQ.passage_text && (
              <div className="card-soft serif-verse" style={{ fontSize: '0.95rem', maxHeight: 240, overflowY: 'auto' }}>
                {renderScript(currentQ.passage_text, prefs.script, prefs.stripVedicAccents)}
              </div>
            )}

            <div className="serif-verse" style={{ whiteSpace: 'pre-wrap' }}>{displayStem(currentQ)}</div>

            {currentQ.list_a && currentQ.list_b && (
              <div className="table-scroll">
                <table className="data-table">
                  <thead><tr><th>List A (सूची-I)</th><th>List B (सूची-II)</th></tr></thead>
                  <tbody>
                    {currentQ.list_a.map((a, i) => (
                      <tr key={i}><td>{a}</td><td>{currentQ.list_b?.[i] ?? ''}</td></tr>
                    ))}
                  </tbody>
                </table>
              </div>
            )}

            {currentQ.statements && (
              <div className="card-soft stack-sm">
                {currentQ.statements.map((st, i) => <div key={i}>{st}</div>)}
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
                    <strong className="mono">{oi + 1}.</strong> {renderScript(opt, prefs.script, prefs.stripVedicAccents)}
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
                <button type="button" className="btn btn-sm btn-primary" disabled={idx === questions.length - 1} onClick={() => jumpTo(idx + 1)}>Save & Next →</button>
              </div>
            </div>
          </div>

          <div className="card stack">
            <h3>Question Palette</h3>
            <div className="row" style={{ fontSize: '0.78rem' }}>
              <span className="chip">● Answered: {counts.answered}</span>
              <span className="chip">■ Not Ans: {counts['not-answered']}</span>
              <span className="chip">◌ Marked: {counts.marked + counts['answered-marked']}</span>
              <span className="chip">□ Unvisited: {counts.unvisited}</span>
            </div>
            <div className="palette-grid">
              {questions.map((q, qi) => (
                <button
                  key={q.id}
                  type="button"
                  className={`pal-btn ${statusOf(q)} ${qi === idx ? 'current' : ''}`}
                  onClick={() => jumpTo(qi)}
                >
                  {qi + 1}
                </button>
              ))}
            </div>
          </div>
        </div>
      ) : null}
    </div>
  );
};
