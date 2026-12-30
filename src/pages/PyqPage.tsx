/*
 * Shriradhakrishnasharnam Informatics — Shriradhakrishna Software Ecosystem
 * Copyright (C) 2026 Shriradhakrishnasharnam Informatics
 * Founder: B. R. Shriradhakrishnasharnam
 * SPDX-License-Identifier: AGPL-3.0-or-later
 */

import React, { useEffect, useMemo, useState } from 'react';
import { useApp } from '../app/AppContext';
import { pickLang } from '../i18n';
import {
  cacheAllPyqSections,
  getCachedPyqFiles,
  loadPyqIndex,
  loadPyqSection,
  pyqPaperToQuestions,
} from '../services/pyqLoader';
import type { PyqIndex, PyqPaper, PyqQuestion, PyqSectionMeta } from '../types/pyq';
import { Icon } from '../components/Icons';

const PAGE_SIZE = 30;

const GROUP_FILTERS: Array<{ id: string; en: string; hi: string; sa: string }> = [
  { id: 'all', en: 'All (9 Sections)', hi: 'सभी (९ खण्ड)', sa: 'सर्वाणि (९)' },
  { id: 'sanskrit', en: 'Sanskrit & Darshan', hi: 'संस्कृत व दर्शन', sa: 'संस्कृत-दर्शनम्' },
  { id: 'gs', en: 'UPSC & UPPSC', hi: 'UPSC व UPPSC', sa: 'UPSC / UPPSC' },
  { id: 'bpsc', en: 'BPSC AEDO & GS', hi: 'BPSC AEDO व GS', sa: 'BPSC-परीक्षाः' },
  { id: 'cs', en: 'Computer Science', hi: 'कंप्यूटर साइंस', sa: 'सङ्गणक-विज्ञानम्' },
  { id: 'pe', en: 'Physical Ed', hi: 'शारीरिक शिक्षा', sa: 'शारीरिक-शिक्षा' },
  { id: 'phd', en: 'PhD Research', hi: 'पीएच.डी. शोध', sa: 'विद्यावारिधि-शोधः' },
];

export const PyqPage: React.FC = () => {
  const { prefs, launchExam, addSRSCard, toast } = useApp();

  const [index, setIndex] = useState<PyqIndex | null>(null);
  const [loadErr, setLoadErr] = useState<string | null>(null);
  const [cachedFiles, setCachedFiles] = useState<Set<string>>(new Set());
  const [downloadingAll, setDownloadingAll] = useState(false);
  const [dlProgress, setDlProgress] = useState({ done: 0, total: 0, label: '' });

  // Hub filters
  const [group, setGroup] = useState<string>('all');
  const [hubQuery, setHubQuery] = useState('');

  // Active paper reader
  const [activeSec, setActiveSec] = useState<PyqSectionMeta | null>(null);
  const [activePaper, setActivePaper] = useState<PyqPaper | null>(null);
  const [activePaperId, setActivePaperId] = useState<string | null>(null);
  const [paperLoading, setPaperLoading] = useState(false);
  const [paperErr, setPaperErr] = useState<string | null>(null);

  // Study controls
  const [studyMode, setStudyMode] = useState<'study' | 'practice'>('study');
  const [showAllAnswers, setShowAllAnswers] = useState(true);
  const [revealedIds, setRevealedIds] = useState<Set<number>>(new Set());
  const [practicePicks, setPracticePicks] = useState<Record<number, string>>({});
  const [paperQuery, setPaperQuery] = useState('');
  const [qFilter, setQFilter] = useState<'all' | 'mnemonic' | 'other' | 'flagged'>('all');
  const [page, setPage] = useState(1);
  const [showKeyGrid, setShowKeyGrid] = useState(false);

  useEffect(() => {
    let cancelled = false;
    (async () => {
      try {
        const idx = await loadPyqIndex();
        const cached = await getCachedPyqFiles();
        if (!cancelled) {
          setIndex(idx);
          setCachedFiles(cached);
        }
      } catch (err) {
        if (!cancelled) setLoadErr(err instanceof Error ? err.message : String(err));
      }
    })();
    return () => { cancelled = true; };
  }, []);

  const openPaper = async (sec: PyqSectionMeta, paperId: string) => {
    setPaperLoading(true);
    setPaperErr(null);
    setActiveSec(sec);
    setActivePaper(null);
    setActivePaperId(paperId);
    setPaperQuery('');
    setQFilter('all');
    setPage(1);
    setRevealedIds(new Set());
    setPracticePicks({});
    setShowKeyGrid(false);
    try {
      const pack = await loadPyqSection(sec.file);
      const found = pack.papers.find((p) => p.id === paperId) ?? null;
      if (!found) {
        setPaperErr(`Paper "${paperId}" was not found in ${sec.file}.`);
      }
      setActivePaper(found);
      setCachedFiles((prev) => new Set(prev).add(sec.file));
      window.scrollTo({ top: 0, behavior: 'smooth' });
    } catch (err) {
      const msg = err instanceof Error ? err.message : String(err);
      setPaperErr(msg);
      toast(`Failed to load paper: ${msg}`);
    } finally {
      setPaperLoading(false);
    }
  };

  const launchPaperInCbt = async (sec: PyqSectionMeta, paperId: string) => {
    try {
      const pack = await loadPyqSection(sec.file);
      const paper = pack.papers.find((p) => p.id === paperId);
      if (!paper) return;
      const qs = pyqPaperToQuestions(paper, sec.title_en);
      if (!qs.length) {
        toast('This paper is descriptive/solved-guide — open in Reader Mode.');
        return;
      }
      launchExam(`${paper.code} · ${paper.title}`, qs, paper.negativeMark || 0);
    } catch (err) {
      toast(`CBT launch error: ${err instanceof Error ? err.message : String(err)}`);
    }
  };

  const handleDownloadAll = async () => {
    if (!index || downloadingAll) return;
    setDownloadingAll(true);
    try {
      await cacheAllPyqSections(index, (done, total, label) => {
        setDlProgress({ done, total, label });
      });
      setCachedFiles(new Set(index.sections.map((s) => s.file)));
      toast(
        prefs.lang === 'hi'
          ? 'सभी ४१ प्रश्नपत्र ऑफ़लाइन सहेजे गए!'
          : prefs.lang === 'sa'
            ? 'सर्वाणि ४१ प्रश्नपत्राणि ऑफ़लाइन रक्षितानि!'
            : 'All 41 PYQ papers cached offline!',
      );
    } catch (err) {
      toast(`Download failed: ${err instanceof Error ? err.message : String(err)}`);
    } finally {
      setDownloadingAll(false);
    }
  };

  const filteredSections = useMemo(() => {
    if (!index) return [];
    const q = hubQuery.trim().toLowerCase();
    return index.sections
      .filter((sec) => group === 'all' || sec.group === group)
      .map((sec) => {
        if (!q) return sec;
        const secMatch = `${sec.title_en} ${sec.title_hi} ${sec.title_sa} ${sec.subtitle_en}`.toLowerCase().includes(q);
        const matchedPapers = sec.papers.filter((p) =>
          `${p.code} ${p.title} ${p.meta} ${p.year ?? ''}`.toLowerCase().includes(q),
        );
        if (secMatch) return sec;
        if (matchedPapers.length) return { ...sec, papers: matchedPapers };
        return null;
      })
      .filter(Boolean) as PyqSectionMeta[];
  }, [index, group, hubQuery]);

  const filteredQuestions = useMemo(() => {
    if (!activePaper?.questions) return [];
    const q = paperQuery.trim().toLowerCase();
    return activePaper.questions.filter((item) => {
      if (qFilter === 'mnemonic' && !item.mnemonic) return false;
      if (qFilter === 'other' && !item.otherOptions) return false;
      if (qFilter === 'flagged' && !item.keyFlag) return false;
      if (!q) return true;
      const hay = `${item.num} ${item.stem} ${item.explanation ?? ''} ${item.otherOptions ?? ''} ${item.mnemonic ?? ''} ${item.part ?? ''} ${item.options.map((o) => o.text).join(' ')}`.toLowerCase();
      return hay.includes(q);
    });
  }, [activePaper, paperQuery, qFilter]);

  const totalPages = Math.max(1, Math.ceil(filteredQuestions.length / PAGE_SIZE));
  const pagedQuestions = useMemo(() => {
    const safePage = Math.min(page, totalPages);
    const start = (safePage - 1) * PAGE_SIZE;
    return filteredQuestions.slice(start, start + PAGE_SIZE);
  }, [filteredQuestions, page, totalPages]);

  const jumpToQuestion = (qNum: number) => {
    if (!activePaper?.questions) return;
    setPaperQuery('');
    setQFilter('all');
    const pos = activePaper.questions.findIndex((x) => x.num === qNum);
    if (pos >= 0) {
      setPage(Math.floor(pos / PAGE_SIZE) + 1);
      window.setTimeout(() => {
        document.getElementById(`pyq-q-${qNum}`)?.scrollIntoView({ behavior: 'smooth', block: 'center' });
      }, 60);
    }
  };

  const toggleReveal = (num: number) => {
    setRevealedIds((prev) => {
      const next = new Set(prev);
      if (next.has(num)) next.delete(num);
      else next.add(num);
      return next;
    });
  };

  const saveQuestionSRS = (q: PyqQuestion) => {
    if (!activePaper) return;
    const ansOpt = q.options.find((o) => o.label === q.answer);
    const back = [
      q.answer ? `Answer: (${q.answer})${ansOpt ? ` ${ansOpt.text}` : ''}` : q.answerNote ? `Answer: ${q.answerNote}` : '',
      q.explanation ?? '',
      q.otherOptions ? `Other Options: ${q.otherOptions}` : '',
      q.mnemonic ? `Mnemonic: ${q.mnemonic}` : '',
    ]
      .filter(Boolean)
      .join('\n\n');
    addSRSCard('exam', `Q.${q.num} (${activePaper.code}): ${q.stem.slice(0, 320)}`, back, activePaper.title, `${activePaper.id}-q${q.num}`);
  };

  if (loadErr) {
    return (
      <div className="card stack">
        <h2>{prefs.lang === 'hi' ? 'श्रीराधाकृष्ण — PYQ महासंग्रह अनुपलब्ध' : prefs.lang === 'sa' ? 'श्रीराधाकृष्णः — PYQ महासङ्ग्रहः अनुपलब्धः' : 'Shriradhakrishna — PYQ Compendium Unavailable'}</h2>
        <p className="muted">{loadErr}</p>
      </div>
    );
  }

  if (!index) {
    return (
      <div className="card stack" style={{ alignItems: 'center', padding: '2.5rem 1rem' }}>
        <strong className="serif-verse">Loading 9 Sections · 41 Papers · 4,066+ Solved PYQs…</strong>
      </div>
    );
  }

  // Active Paper View (Study Reader + Practice Mode + Descriptive + Notes)
  if (activeSec) {
    const canLaunchCbt = activePaper?.kind === 'objective' && (activePaper.answeredCount ?? 0) >= 5;
    return (
      <div className="stack">
        {/* Sticky Paper Action Bar */}
        <div className="pyq-sticky-bar card stack-sm">
          <div className="row-between">
            <div className="row">
              <button
                type="button"
                className="btn btn-sm"
                onClick={() => {
                  setActiveSec(null);
                  setActivePaper(null);
                }}
              >
                ← {prefs.lang === 'hi' ? 'सभी प्रश्नपत्र' : prefs.lang === 'sa' ? 'सर्वाणि पत्राणि' : 'All Papers'}
              </button>
              <span className="chip chip-soft">Section {activeSec.num}</span>
              {activePaper && <span className="chip chip-secondary mono">{activePaper.code}</span>}
              {activePaper?.negativeMark ? (
                <span className="chip">-{activePaper.negativeMark}× neg</span>
              ) : null}
            </div>
            {activePaper && canLaunchCbt && (
              <button type="button" className="btn btn-sm btn-primary" onClick={() => launchPaperInCbt(activeSec, activePaper.id)}>
                <Icon name="exam" size={16} style={prefs.iconStyle} />
                {prefs.lang === 'hi' ? 'टाइम्ड CBT शुरू करें' : prefs.lang === 'sa' ? 'CBT परीक्षां आरभतु' : 'Start Timed CBT'}
              </button>
            )}
          </div>

          {activePaper && (
            <div>
              <h2 style={{ fontSize: 'clamp(1.08rem, 2.1vw, 1.38rem)' }}>{activePaper.title}</h2>
              {activePaper.meta && <p className="muted" style={{ fontSize: '0.82rem', marginTop: '0.2rem' }}>{activePaper.meta}</p>}
            </div>
          )}

          {activePaper && (activePaper.kind === 'objective' || activePaper.kind === 'solved_guide') && (
            <div className="row-between" style={{ gap: '0.5rem' }}>
              <div className="row">
                <button
                  type="button"
                  className={`chip ${studyMode === 'study' ? 'active' : ''}`}
                  onClick={() => setStudyMode('study')}
                >
                  {prefs.lang === 'hi' ? 'अध्ययन मोड' : prefs.lang === 'sa' ? 'अध्ययन-विधिः' : 'Study Mode'}
                </button>
                <button
                  type="button"
                  className={`chip ${studyMode === 'practice' ? 'active' : ''}`}
                  onClick={() => {
                    setStudyMode('practice');
                    setShowAllAnswers(false);
                  }}
                >
                  {prefs.lang === 'hi' ? 'क्विज़ अभ्यास' : prefs.lang === 'sa' ? 'अभ्यास-विधिः' : 'Practice Quiz'}
                </button>
                {studyMode === 'study' && (
                  <button
                    type="button"
                    className={`chip ${showAllAnswers ? 'chip-soft' : ''}`}
                    onClick={() => setShowAllAnswers((v) => !v)}
                  >
                    {showAllAnswers
                      ? (prefs.lang === 'hi' ? 'उत्तर छिपाएँ' : prefs.lang === 'sa' ? 'उत्तराणि गोपयतु' : 'Hide Answers')
                      : (prefs.lang === 'hi' ? 'सभी उत्तर दिखाएँ' : prefs.lang === 'sa' ? 'सर्वाणि उत्तराणि' : 'Reveal All Answers')}
                  </button>
                )}
                <button
                  type="button"
                  className={`chip ${showKeyGrid ? 'active' : ''}`}
                  onClick={() => setShowKeyGrid((v) => !v)}
                >
                  {prefs.lang === 'hi' ? 'उत्तरमाला ग्रिड' : prefs.lang === 'sa' ? 'उत्तरमाला' : 'Answer Key Grid'}
                </button>
                <button type="button" className="chip no-print" onClick={() => window.print()}>
                  {prefs.lang === 'hi' ? 'प्रिंट / PDF' : prefs.lang === 'sa' ? 'मुद्रणम्' : 'Print'}
                </button>
              </div>
              <input
                type="search"
                className="input"
                style={{ maxWidth: 260, minHeight: 36, padding: '0.28rem 0.72rem', fontSize: '0.84rem' }}
                placeholder={prefs.lang === 'hi' ? 'प्रश्न, विकल्प या ट्रिक खोजें…' : 'Search Q, option, or trick…'}
                value={paperQuery}
                onChange={(e) => {
                  setPaperQuery(e.target.value);
                  setPage(1);
                }}
              />
            </div>
          )}

          {activePaper && (activePaper.kind === 'objective' || activePaper.kind === 'solved_guide') && (
            <div className="row" style={{ gap: '0.4rem' }}>
              {([
                ['all', `All (${activePaper.questionCount})`],
                ['other', `Other Options (${activePaper.otherOptionsCount ?? 0})`],
                ['mnemonic', `Mnemonics (${activePaper.mnemonicCount ?? 0})`],
                ['flagged', `Key Flags (${activePaper.flaggedCount ?? 0})`],
              ] as const).map(([id, lbl]) => (
                <button
                  key={id}
                  type="button"
                  className={`chip ${qFilter === id ? 'active' : ''}`}
                  onClick={() => {
                    setQFilter(id);
                    setPage(1);
                  }}
                >
                  {lbl}
                </button>
              ))}
            </div>
          )}
        </div>

        {/* Collapsible Answer Key Grid */}
        {showKeyGrid && activePaper?.questions && (
          <div className="card stack-sm">
            <div className="row-between">
              <strong style={{ fontFamily: 'var(--font-serif)' }}>Answer Key Quick-Jump ({activePaper.questions.length} Qs)</strong>
              <span className="muted" style={{ fontSize: '0.78rem' }}>* = Official key caveat / discrepancy flagged</span>
            </div>
            <div className="pyq-key-grid">
              {activePaper.questions.map((q) => (
                <button
                  key={q.num}
                  type="button"
                  className={`pyq-key-cell ${q.keyFlag ? 'flagged' : ''}`}
                  onClick={() => jumpToQuestion(q.num)}
                >
                  <span>{q.num}.</span>
                  <strong>{q.answer || (q.answerNote ? 'N' : '—')}{q.keyFlag ? '*' : ''}</strong>
                </button>
              ))}
            </div>
          </div>
        )}

        {paperLoading && (
          <div className="card stack" style={{ alignItems: 'center', padding: '2.5rem' }}>
            <strong className="serif-verse">Loading complete paper with explanations, other options &amp; mnemonics…</strong>
          </div>
        )}

        {!paperLoading && paperErr && (
          <div className="card stack" style={{ borderColor: 'var(--err)' }}>
            <h3>{prefs.lang === 'hi' ? 'श्रीराधाकृष्ण — प्रश्नपत्र लोड नहीं हो सका' : prefs.lang === 'sa' ? 'श्रीराधाकृष्णः — प्रश्नपत्रं न लब्धम्' : 'Shriradhakrishna — Could not load paper'}</h3>
            <p className="muted">{paperErr}</p>
            <div className="row">
              {activePaperId && (
                <button type="button" className="btn btn-sm btn-primary" onClick={() => openPaper(activeSec, activePaperId)}>
                  Retry
                </button>
              )}
              <button
                type="button"
                className="btn btn-sm"
                onClick={() => {
                  setActiveSec(null);
                  setActivePaper(null);
                  setPaperErr(null);
                }}
              >
                ← Back to All Papers
              </button>
            </div>
          </div>
        )}

        {/* Descriptive PhD Papers & STET CS Rapid-Fire Notes */}
        {activePaper && (activePaper.kind === 'descriptive' || activePaper.kind === 'notes') && (
          <div className="card stack">
            {(activePaper.blocks ?? []).map((blk, i) => {
              if (blk.type === 'heading') {
                return <h3 key={i} style={{ color: 'var(--accent)', marginTop: '0.5rem' }}>{blk.text}</h3>;
              }
              if (blk.type === 'table') {
                return (
                  <div key={i} className="table-scroll">
                    <table className="data-table">
                      <thead>
                        <tr>
                          {(blk.rows[0] ?? []).map((h, hi) => <th key={hi}>{h}</th>)}
                        </tr>
                      </thead>
                      <tbody>
                        {blk.rows.slice(1).map((row, ri) => (
                          <tr key={ri}>
                            {row.map((cell, ci) => <td key={ci} style={{ whiteSpace: 'pre-wrap' }}>{cell}</td>)}
                          </tr>
                        ))}
                      </tbody>
                    </table>
                  </div>
                );
              }
              return <p key={i} className="ink-2" style={{ whiteSpace: 'pre-wrap', lineHeight: 1.75 }}>{blk.text}</p>;
            })}
          </div>
        )}

        {/* Objective & Solved-Guide Questions */}
        {activePaper && (activePaper.kind === 'objective' || activePaper.kind === 'solved_guide') && (
          <>
            {pagedQuestions.length === 0 ? (
              <div className="card stack" style={{ alignItems: 'center', padding: '2rem' }}>
                <p className="muted">No questions match this filter/search.</p>
              </div>
            ) : (
              <div className="stack">
                {pagedQuestions.map((q) => {
                  const pick = practicePicks[q.num];
                  const isRevealed =
                    (studyMode === 'study' && (showAllAnswers || revealedIds.has(q.num))) ||
                    (studyMode === 'practice' && (pick !== undefined || revealedIds.has(q.num)));
                  const passageText = q.passageId ? activePaper.passages?.[q.passageId] : undefined;

                  return (
                    <article
                      key={q.num}
                      id={`pyq-q-${q.num}`}
                      className={`card pyq-q-card stack-sm ${q.keyFlag ? 'has-flag' : ''}`}
                    >
                      <div className="row-between">
                        <div className="row">
                          <span className="pyq-q-badge mono">Q.{q.num}</span>
                          {q.part && <span className="chip" style={{ fontSize: '0.72rem' }}>{q.part}</span>}
                          {q.keyFlag && (
                            <span className="pyq-flag-pill">
                              ! {prefs.lang === 'hi' ? 'कुंजी टिप्पणी / विवादित' : 'Official Key Caveat'}
                            </span>
                          )}
                          {q.mnemonic && (
                            <span className="pyq-mnem-pill">
                              {prefs.lang === 'hi' ? 'ट्रिक उपलब्ध' : prefs.lang === 'sa' ? 'स्मरण-सूत्रम्' : 'Mnemonic'}
                            </span>
                          )}
                        </div>
                        <div className="row no-print">
                          <button type="button" className="btn btn-sm" onClick={() => saveQuestionSRS(q)}>
                            + SRS
                          </button>
                          {!(studyMode === 'study' && showAllAnswers) && (
                            <button type="button" className="btn btn-sm" onClick={() => toggleReveal(q.num)}>
                              {isRevealed ? 'Hide' : 'Show Solution'}
                            </button>
                          )}
                        </div>
                      </div>

                      {passageText && (
                        <details className="pyq-passage-box">
                          <summary>
                            {prefs.lang === 'hi' ? 'गद्यांश / निर्देश देखें' : prefs.lang === 'sa' ? 'गद्यांशः / निर्देशः' : 'View Passage / Directions'}
                          </summary>
                          <p style={{ whiteSpace: 'pre-wrap', marginTop: '0.45rem', lineHeight: 1.72 }}>{passageText}</p>
                        </details>
                      )}

                      <div className="pyq-stem" style={{ whiteSpace: 'pre-wrap' }}>{q.stem}</div>

                      {q.tables?.map((tbl, ti) => (
                        <div key={ti} className="table-scroll">
                          <table className="data-table">
                            <tbody>
                              {tbl.map((row, ri) => (
                                <tr key={ri}>
                                  {row.map((cell, ci) => <td key={ci}>{cell}</td>)}
                                </tr>
                              ))}
                            </tbody>
                          </table>
                        </div>
                      ))}

                      {q.options.length > 0 && (
                        <div className="grid-2" style={{ gap: '0.5rem' }}>
                          {q.options.map((opt) => {
                            const isCorrect = q.answer === opt.label;
                            const isChosen = pick === opt.label;
                            let cls = 'pyq-opt';
                            if (isRevealed && isCorrect) cls += ' is-correct';
                            else if (isRevealed && isChosen && !isCorrect) cls += ' is-wrong';
                            else if (isChosen) cls += ' is-picked';

                            return (
                              <button
                                key={opt.label}
                                type="button"
                                className={cls}
                                onClick={() => {
                                  if (studyMode === 'practice') {
                                    setPracticePicks((prev) => ({ ...prev, [q.num]: opt.label }));
                                  } else {
                                    toggleReveal(q.num);
                                  }
                                }}
                              >
                                <span className="pyq-opt-label mono">{opt.label}</span>
                                <span className="pyq-opt-text">{opt.text}</span>
                                {isRevealed && isCorrect && <span className="pyq-opt-mark" aria-label="Correct">✓</span>}
                                {isRevealed && isChosen && !isCorrect && <span className="pyq-opt-mark" aria-label="Incorrect">✗</span>}
                              </button>
                            );
                          })}
                        </div>
                      )}

                      {isRevealed && (
                        <div className="pyq-analysis-stack">
                          {pick !== undefined && q.answer && (
                            <div
                              className="pyq-answer-line"
                              style={pick === q.answer ? undefined : { background: 'var(--err-soft)', borderColor: 'var(--err)' }}
                            >
                              <strong>
                                {pick === q.answer
                                  ? (prefs.lang === 'hi' ? '✓ जय श्रीराधाकृष्ण! आपका उत्तर सही है।' : prefs.lang === 'sa' ? '✓ जय श्रीराधाकृष्णः! भवतः उत्तरं सम्यक् अस्ति।' : '✓ Jai Shriradhakrishna! Correct Answer!')
                                  : (prefs.lang === 'hi' ? '✗ श्रीराधाकृष्ण — गलत उत्तर, कृपया सही विकल्प देखें।' : prefs.lang === 'sa' ? '✗ श्रीराधाकृष्णः — असमीचीनम् उत्तरम्, सम्यक् विकल्पं पश्यतु।' : '✗ Shriradhakrishna — Incorrect, please review the correct option.')}
                              </strong>
                            </div>
                          )}
                          {(q.answer || q.answerNote) && (
                            <div className="pyq-answer-line">
                              <strong>
                                {prefs.lang === 'hi' ? 'जय श्रीराधाकृष्ण · सही उत्तर:' : prefs.lang === 'sa' ? 'जय श्रीराधाकृष्णः · सम्यक् उत्तरम्:' : 'Shriradhakrishna · Correct Answer:'}
                              </strong>{' '}
                              <span className="mono">{q.answer ? `(${q.answer})${q.keyFlag ? '*' : ''}` : q.answerNote}</span>
                              {q.answer && q.options.find((o) => o.label === q.answer) && (
                                <span className="ink-2"> — {q.options.find((o) => o.label === q.answer)?.text}</span>
                              )}
                            </div>
                          )}

                          {q.explanation && (
                            <div className="pyq-callout pyq-callout-exp">
                              <div className="pyq-callout-title">
                                <Icon name="book" size={16} style={prefs.iconStyle} />
                                {prefs.lang === 'hi'
                                  ? 'व्याख्यात्मक हल (Explanation)'
                                  : prefs.lang === 'sa'
                                    ? 'व्याख्यात्मकं समाधानम्'
                                    : 'Explanation & Solution'}
                              </div>
                              <p style={{ whiteSpace: 'pre-wrap' }}>{q.explanation}</p>
                            </div>
                          )}

                          {q.otherOptions && (
                            <div className="pyq-callout pyq-callout-other">
                              <div className="pyq-callout-title">
                                <Icon name="atlas" size={16} style={prefs.iconStyle} />
                                {prefs.lang === 'hi'
                                  ? 'अन्य विकल्प क्यों / किसके लिए सही हैं (Other Options Explained)'
                                  : prefs.lang === 'sa'
                                    ? 'अन्य-विकल्प-विश्लेषणम्'
                                    : 'Other Options Explained (Future Exam Reference)'}
                              </div>
                              <p style={{ whiteSpace: 'pre-wrap' }}>{q.otherOptions}</p>
                            </div>
                          )}

                          {q.mnemonic && (
                            <div className="pyq-callout pyq-callout-mnem">
                              <div className="pyq-callout-title">
                                <Icon name="acharya" size={16} style={prefs.iconStyle} />
                                {prefs.lang === 'hi'
                                  ? 'याद रखने की ट्रिक / सूत्र (Mnemonic & Shortcut)'
                                  : prefs.lang === 'sa'
                                    ? 'स्मरण-सूत्रम् (Mnemonic)'
                                    : 'Memory Trick & Mnemonic'}
                              </div>
                              <p style={{ whiteSpace: 'pre-wrap' }}>{q.mnemonic}</p>
                            </div>
                          )}
                        </div>
                      )}
                    </article>
                  );
                })}
              </div>
            )}

            {/* Pagination Bar */}
            {totalPages > 1 && (
              <div className="card row-between no-print">
                <button
                  type="button"
                  className="btn btn-sm"
                  disabled={page <= 1}
                  onClick={() => {
                    setPage((p) => Math.max(1, p - 1));
                    window.scrollTo({ top: 0, behavior: 'smooth' });
                  }}
                >
                  ← Previous
                </button>
                <span className="muted mono" style={{ fontSize: '0.84rem' }}>
                  Page {Math.min(page, totalPages)} / {totalPages} ({filteredQuestions.length} Qs)
                </span>
                <button
                  type="button"
                  className="btn btn-sm btn-primary"
                  disabled={page >= totalPages}
                  onClick={() => {
                    setPage((p) => Math.min(totalPages, p + 1));
                    window.scrollTo({ top: 0, behavior: 'smooth' });
                  }}
                >
                  Next →
                </button>
              </div>
            )}
          </>
        )}
      </div>
    );
  }

  // Compendium Landing Hub (9 Sections · 41 Papers)
  return (
    <div className="stack">
      <section className="hero-banner pyq-hero stack">
        <div className="row-between">
          <div className="row">
            <span className="greeting-pill">
              {prefs.lang === 'hi'
                ? 'विगत वर्ष प्रश्नपत्र महासंग्रह'
                : prefs.lang === 'sa'
                  ? 'विगतवर्ष-प्रश्नपत्र-महासङ्ग्रहः'
                  : 'Consolidated PYQ Compendium'}
            </span>
            <span className="chip chip-secondary">Master Edition · {index.totalSections} Sections</span>
          </div>
          <button
            type="button"
            className="btn btn-sm btn-primary"
            disabled={downloadingAll}
            onClick={handleDownloadAll}
          >
            <Icon name="backup" size={16} style={prefs.iconStyle} />
            {downloadingAll
              ? `Saving ${dlProgress.done}/${dlProgress.total}…`
              : cachedFiles.size >= index.sections.length
                ? (prefs.lang === 'hi' ? 'सभी ४१ पेपर ऑफ़लाइन सुरक्षित' : 'All 41 Papers Cached Offline')
                : (prefs.lang === 'hi' ? 'सभी ४१ पेपर ऑफ़लाइन डाउनलोड करें' : 'Download All 41 Offline (~942 KB)')}
          </button>
        </div>

        <div>
          <h1 style={{ fontSize: 'clamp(1.38rem, 2.8vw, 1.95rem)' }}>
            {prefs.lang === 'hi'
              ? 'पूर्व-वर्ष प्रश्नपत्र, हल, अन्य विकल्प विश्लेषण व ट्रिक्स'
              : prefs.lang === 'sa'
                ? 'विगतवर्ष-प्रश्नपत्राणि, समाधानं, विकल्प-विश्लेषणं स्मरण-सूत्राणि च'
                : 'Previous Year Papers, Solutions, Option Analysis & Mnemonics'}
          </h1>
          <p className="ink-2" style={{ marginTop: '0.25rem' }}>
            Complete A-to-Z solved archive covering PhD Research, UPHESC, UPSC CSE &amp; EPFO APFC, UGC NET Code 73, BPSC AEDO &amp; GS, Bihar STET (CS &amp; PE), UPPSC PCS, HPSC &amp; RPSC Darshan.
          </p>
        </div>

        <div className="pyq-stat-strip">
          <div className="pyq-stat-tile"><strong>{index.totalPapers}</strong><span>Papers &amp; Sets</span></div>
          <div className="pyq-stat-tile"><strong>{index.totalObjectiveQuestions.toLocaleString('en-IN')}</strong><span>Solved MCQs</span></div>
          <div className="pyq-stat-tile"><strong>{index.totalOtherOptions.toLocaleString('en-IN')}</strong><span>Other-Option Notes</span></div>
          <div className="pyq-stat-tile"><strong>{index.totalMnemonics.toLocaleString('en-IN')}</strong><span>Mnemonics &amp; Tricks</span></div>
          <div className="pyq-stat-tile"><strong>{index.totalFlagged}</strong><span>Official Key Flags</span></div>
        </div>
      </section>

      {/* Filters & Search */}
      <div className="card stack-sm">
        <div className="row-between">
          <div className="row" style={{ gap: '0.4rem' }}>
            {GROUP_FILTERS.map((g) => (
              <button
                key={g.id}
                type="button"
                className={`chip ${group === g.id ? 'active' : ''}`}
                onClick={() => setGroup(g.id)}
              >
                {pickLang(prefs.lang, { en: g.en, hi: g.hi, sa: g.sa })}
              </button>
            ))}
          </div>
          <input
            type="search"
            className="input"
            style={{ maxWidth: 290, minHeight: 38, padding: '0.3rem 0.78rem', fontSize: '0.86rem' }}
            placeholder={prefs.lang === 'hi' ? 'परीक्षा, वर्ष या कोड खोजें (जैसे RPSC, 2026)…' : 'Filter by exam, year, or code…'}
            value={hubQuery}
            onChange={(e) => setHubQuery(e.target.value)}
          />
        </div>
      </div>

      {/* 9 Exam Sections & All 41 Paper Cards */}
      <div className="stack">
        {filteredSections.map((sec) => {
          const isCached = cachedFiles.has(sec.file);
          return (
            <section key={sec.id} className="card stack">
              <div className="row-between">
                <div>
                  <div className="row" style={{ gap: '0.45rem', marginBottom: '0.18rem' }}>
                    <span className="chip chip-soft">Section {sec.num}</span>
                    <span className="chip">{sec.paperCount} Papers</span>
                    <span className="muted" style={{ fontSize: '0.78rem' }}>{sec.sizeKB} KB</span>
                    {isCached && <span className="pyq-offline-pill">✓ Offline</span>}
                  </div>
                  <h2 style={{ fontSize: '1.22rem' }}>
                    {pickLang(prefs.lang, { en: sec.title_en, hi: sec.title_hi, sa: sec.title_sa })}
                  </h2>
                  <p className="muted" style={{ fontSize: '0.84rem' }}>{sec.subtitle_en}</p>
                </div>
              </div>

              <div className="grid-2">
                {sec.papers.map((p) => {
                  const canCbt = p.kind === 'objective' && p.answeredCount >= 5;
                  return (
                    <div key={p.id} className="pyq-paper-card stack-sm">
                      <div className="row-between">
                        <span className="chip chip-secondary mono">{p.code}</span>
                        <span className="muted" style={{ fontSize: '0.76rem' }}>
                          {p.kind === 'descriptive'
                            ? 'Descriptive'
                            : p.kind === 'notes'
                              ? `${p.questionCount} Notes`
                              : p.kind === 'solved_guide'
                                ? `${p.questionCount} Solved`
                                : `${p.questionCount} Qs`}
                          {p.year ? ` · ${p.year}` : ''}
                        </span>
                      </div>

                      <h3 style={{ fontSize: '0.98rem', lineHeight: 1.42 }}>{p.title}</h3>

                      <div className="row" style={{ gap: '0.32rem', fontSize: '0.72rem' }}>
                        {p.otherOptionsCount > 0 && <span className="pyq-mini-tag other">Other Opts: {p.otherOptionsCount}</span>}
                        {p.mnemonicCount > 0 && <span className="pyq-mini-tag mnem">Mnemonics: {p.mnemonicCount}</span>}
                        {p.flaggedCount > 0 && <span className="pyq-mini-tag flag">Key Flags: {p.flaggedCount}</span>}
                      </div>

                      <div className="row" style={{ marginTop: 'auto', paddingTop: '0.25rem' }}>
                        <button type="button" className="btn btn-sm btn-primary" onClick={() => openPaper(sec, p.id)}>
                          {prefs.lang === 'hi' ? 'पढ़ें व हल देखें' : prefs.lang === 'sa' ? 'पठतु' : 'Read & Study'} →
                        </button>
                        {canCbt && (
                          <button type="button" className="btn btn-sm" onClick={() => launchPaperInCbt(sec, p.id)}>
                            <Icon name="exam" size={14} style={prefs.iconStyle} />
                            CBT Mock
                          </button>
                        )}
                      </div>
                    </div>
                  );
                })}
              </div>
            </section>
          );
        })}
      </div>
    </div>
  );
};
