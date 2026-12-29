/*
 * Shriradhakrishnasharnam Informatics — Shriradhakrishna Software Ecosystem
 * Copyright (C) 2026 Shriradhakrishnasharnam Informatics
 * Founder: B. R. Shriradhakrishnasharnam
 * SPDX-License-Identifier: AGPL-3.0-or-later
 */

import React, { useState } from 'react';
import { useApp } from '../app/AppContext';
import { renderScript } from '../utils/sanskrit/transliterate';

export const CurriculumPage: React.FC = () => {
  const { data, prefs, completedLessons, toggleLessonComplete, addSRSCard, routeParam } = useApp();
  const initialTier = routeParam ? data.tiers.findIndex((t) => t.id === routeParam) : 0;
  const [tierIdx, setTierIdx] = useState(initialTier >= 0 ? initialTier : 0);
  const [lockedDecode, setLockedDecode] = useState(true);
  const [revealed, setRevealed] = useState<Record<string, boolean>>({});
  const [wbAnswers, setWbAnswers] = useState<Record<string, string>>({});
  const [quizPick, setQuizPick] = useState<number | null>(null);

  const tier = data.tiers[tierIdx];
  if (!tier) return <p className="muted">Loading curriculum…</p>;

  const doneInTier = tier.lessons.filter((l) => completedLessons.includes(l.id)).length;

  return (
    <div className="stack">
      <div className="row-between">
        <div>
          <h1>संस्कृतप्रवेशः — 11-Tier Zero-to-Śāstra Curriculum</h1>
          <p className="muted">Completed: {completedLessons.length} / {data.tiers.reduce((a, t) => a + t.lessons.length, 0)} lessons</p>
        </div>
        <button type="button" className={`chip ${lockedDecode ? 'active' : ''}`} onClick={() => setLockedDecode((v) => !v)}>
          {lockedDecode ? '🔒 Locked-Until-Decoded: ON' : '🔓 Decode Visible'}
        </button>
      </div>

      {/* Tier selector chips */}
      <div className="row">
        {data.tiers.map((t, i) => (
          <button
            key={t.id}
            type="button"
            className={`chip ${i === tierIdx ? 'active' : ''}`}
            onClick={() => { setTierIdx(i); setQuizPick(null); }}
          >
            सोपान {t.number}
          </button>
        ))}
      </div>

      <section className="card stack">
        <div className="row-between">
          <div>
            <h2>{tier.title_sa}</h2>
            <p className="muted">{tier.title_en} — {tier.subtitle_en}</p>
          </div>
          <span className="chip chip-soft">{doneInTier} / {tier.lessons.length} done</span>
        </div>

        <div className="stack">
          {tier.lessons.map((lesson) => {
            const isDone = completedLessons.includes(lesson.id);
            const show = !lockedDecode || revealed[lesson.id];
            return (
              <article key={lesson.id} className="card-soft stack-sm">
                <div className="row-between">
                  <div>
                    <strong style={{ fontFamily: 'var(--font-serif)' }}>{lesson.title_sa}</strong>
                    <div className="muted" style={{ fontSize: '0.82rem' }}>{lesson.title_en}</div>
                  </div>
                  <div className="row">
                    {lockedDecode && (
                      <button type="button" className="btn btn-sm" onClick={() => setRevealed((p) => ({ ...p, [lesson.id]: !p[lesson.id] }))}>
                        {show ? 'Hide Decode' : 'Reveal Decode'}
                      </button>
                    )}
                    <button type="button" className={`btn btn-sm ${isDone ? 'btn-primary' : ''}`} onClick={() => toggleLessonComplete(lesson.id)}>
                      {isDone ? '✓ Done' : 'Mark Complete'}
                    </button>
                  </div>
                </div>
                <p className="ink-2">{prefs.lang === 'en' ? lesson.concept_en : prefs.lang === 'sa' ? lesson.concept_sa : lesson.concept_hi}</p>

                {lesson.examples.map((ex, ei) => (
                  <div key={ei} className="card" style={{ padding: '0.75rem' }}>
                    <p className="serif-verse">{renderScript(ex.sa, prefs.script, prefs.stripVedicAccents)}</p>
                    {show ? (
                      <p className="ink-2" style={{ fontSize: '0.88rem' }}>{ex.decode}</p>
                    ) : (
                      <p className="muted" style={{ fontSize: '0.82rem' }}>[Locked — try decoding first, then click Reveal Decode]</p>
                    )}
                    <button type="button" className="btn btn-sm" style={{ marginTop: '0.35rem' }} onClick={() => addSRSCard('grammar', ex.sa, ex.decode, tier.title_en)}>
                      + SRS Card
                    </button>
                  </div>
                ))}

                {lesson.workbook.map((wb, wi) => {
                  const wk = `${lesson.id}-wb-${wi}`;
                  return (
                    <div key={wi} className="stack-sm" style={{ marginTop: '0.25rem' }}>
                      <strong style={{ fontSize: '0.86rem' }}>Workbook: {wb.prompt}</strong>
                      <div className="row">
                        <input
                          className="input"
                          style={{ flex: 1, minWidth: 200 }}
                          value={wbAnswers[wk] ?? ''}
                          onChange={(e) => setWbAnswers((p) => ({ ...p, [wk]: e.target.value }))}
                          placeholder={wb.hint}
                        />
                        {show && <span className="chip chip-soft">Key: {wb.answer}</span>}
                      </div>
                    </div>
                  );
                })}
              </article>
            );
          })}
        </div>

        {/* Tier Readiness Exam */}
        {tier.readiness_quiz.length > 0 && (
          <div className="card stack-sm">
            <h3>Readiness Exam — सोपानम् {tier.number}</h3>
            {tier.readiness_quiz.map((q, qi) => (
              <div key={qi} className="stack-sm">
                <p className="serif-verse">{q.stem}</p>
                <div className="grid-2">
                  {q.options.map((opt, oi) => (
                    <button
                      key={oi}
                      type="button"
                      className="btn"
                      style={{
                        justifyContent: 'flex-start', borderRadius: 'var(--radius-md)',
                        background: quizPick === null ? undefined : oi === q.correct_index ? 'var(--ok-soft)' : quizPick === oi ? 'var(--err-soft)' : undefined,
                      }}
                      onClick={() => setQuizPick(oi)}
                    >
                      {opt}
                    </button>
                  ))}
                </div>
                {quizPick !== null && <p className="ink-2">{q.explanation}</p>}
              </div>
            ))}
          </div>
        )}
      </section>
    </div>
  );
};
