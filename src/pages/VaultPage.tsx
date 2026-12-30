/*
 * Shriradhakrishnasharnam Informatics — Shriradhakrishna Software Ecosystem
 * Copyright (C) 2026 Shriradhakrishnasharnam Informatics
 * Founder: B. R. Shriradhakrishnasharnam
 * SPDX-License-Identifier: AGPL-3.0-or-later
 */

import React, { useMemo, useState } from 'react';
import { useApp } from '../app/AppContext';
import type { MistakeEntry, SRSCard } from '../types/models';
import { isCardDue, reviewSM2 } from '../utils/sm2';
import { renderScript } from '../utils/sanskrit/transliterate';
import { vaultDelete, vaultPut } from '../services/vault';
import { hasMathDelimiters, MathText } from '../components/MathText';

const MISTAKE_TAGS: Array<MistakeEntry['tag']> = ['स्मृति-दोष', 'सूत्र-भ्रम', 'शीघ्रता-त्रुटि', 'तर्क-दोष'];

export const VaultPage: React.FC = () => {
  const { srsCards, mistakes, attempts, allQuestions, prefs, updatePrefs, refreshVault, launchExam, toast } = useApp();
  const [tab, setTab] = useState<'srs' | 'mistakes' | 'analytics' | 'cutoff'>('srs');
  const [deckFilter, setDeckFilter] = useState<'all' | SRSCard['deck']>('all');
  const [showBack, setShowBack] = useState(false);

  const dueCards = useMemo(() => {
    return srsCards.filter((c) => isCardDue(c) && (deckFilter === 'all' || c.deck === deckFilter));
  }, [srsCards, deckFilter]);

  const currentCard = dueCards[0] ?? null;

  const rateCard = async (quality: 0 | 1 | 2 | 3 | 4 | 5) => {
    if (!currentCard) return;
    const updated = reviewSM2(currentCard, quality);
    await vaultPut('srs', updated);
    await refreshVault();
    setShowBack(false);
    toast(`Scheduled next review in ${updated.interval} day(s)`);
  };

  const domainAccuracy = useMemo(() => {
    const map: Record<string, { total: number; correct: number }> = {};
    for (const a of attempts) {
      for (const [dom, s] of Object.entries(a.byDomain)) {
        if (!map[dom]) map[dom] = { total: 0, correct: 0 };
        map[dom].total += s.total;
        map[dom].correct += s.correct;
      }
    }
    return Object.entries(map).map(([domain, st]) => ({
      domain,
      pct: Math.round((st.correct / Math.max(1, st.total)) * 100),
      ...st,
    }));
  }, [attempts]);

  const avgPct = attempts.length
    ? Math.round(attempts.reduce((sum, a) => sum + (a.score / Math.max(1, a.maxScore)) * 100, 0) / attempts.length)
    : 0;
  const estOutOf300 = Math.round((avgPct / 100) * 300);

  return (
    <div className="stack">
      <div className="hero-banner row-between">
        <div>
          <h2>व्यक्तिगत-कोशः · Personal Vault</h2>
          <p className="muted">Local-first IndexedDB vault (`shriradhakrishna_pratispardha_vault`) — SM-2 spaced repetition, त्रुटि-पुस्तिका, analytics &amp; cutoff estimator.</p>
        </div>
        <div className="row">
          <button type="button" className={`chip ${tab === 'srs' ? 'active' : ''}`} onClick={() => setTab('srs')}>SM-2 SRS ({dueCards.length} due)</button>
          <button type="button" className={`chip ${tab === 'mistakes' ? 'active' : ''}`} onClick={() => setTab('mistakes')}>त्रुटि-पुस्तिका ({mistakes.length})</button>
          <button type="button" className={`chip ${tab === 'analytics' ? 'active' : ''}`} onClick={() => setTab('analytics')}>Analytics ({attempts.length})</button>
          <button type="button" className={`chip ${tab === 'cutoff' ? 'active' : ''}`} onClick={() => setTab('cutoff')}>Cutoff Estimator</button>
        </div>
      </div>

      {tab === 'srs' && (
        <div className="card stack">
          <div className="row-between">
            <div className="row">
              {(['all', 'kanthapatha', 'grammar', 'exam', 'mnemonics'] as const).map((dk) => (
                <button key={dk} type="button" className={`chip ${deckFilter === dk ? 'active' : ''}`} onClick={() => { setDeckFilter(dk); setShowBack(false); }}>
                  {dk} ({srsCards.filter((c) => dk === 'all' || c.deck === dk).length})
                </button>
              ))}
            </div>
            <span className="muted">{dueCards.length} due now</span>
          </div>

          {currentCard ? (
            <div className="card-soft stack" style={{ padding: '1.6rem', textAlign: 'center' }}>
              <span className="chip chip-soft" style={{ alignSelf: 'center' }}>{currentCard.deck} · Interval {currentCard.interval}d · Ease {currentCard.ease}</span>
              <div className="serif-verse" style={{ fontSize: '1.22rem' }}>
                {currentCard.deck === 'mnemonics' || hasMathDelimiters(currentCard.front)
                  ? <MathText text={currentCard.front} />
                  : renderScript(currentCard.front, prefs.script, prefs.stripVedicAccents)}
              </div>
              {showBack ? (
                <div className="stack" style={{ borderTop: '1px solid var(--border)', paddingTop: '0.9rem' }}>
                  <div style={{ fontSize: '1rem', whiteSpace: 'pre-wrap' }}>
                    {currentCard.deck === 'mnemonics' || hasMathDelimiters(currentCard.back)
                      ? <MathText text={currentCard.back} />
                      : renderScript(currentCard.back, prefs.script, prefs.stripVedicAccents)}
                  </div>
                  {currentCard.citation && <div className="muted" style={{ fontSize: '0.82rem' }}>{currentCard.citation}</div>}
                  <div className="row" style={{ justifyContent: 'center' }}>
                    <button type="button" className="btn btn-sm" onClick={() => rateCard(1)}>Again (1d)</button>
                    <button type="button" className="btn btn-sm" onClick={() => rateCard(3)}>Hard</button>
                    <button type="button" className="btn btn-sm btn-primary" onClick={() => rateCard(4)}>Good</button>
                    <button type="button" className="btn btn-sm" onClick={() => rateCard(5)}>Easy</button>
                  </div>
                </div>
              ) : (
                <button type="button" className="btn btn-primary" style={{ alignSelf: 'center' }} onClick={() => setShowBack(true)}>Reveal Answer</button>
              )}
            </div>
          ) : (
            <div className="card-soft muted">
              All caught up! Add verses from the Library, Svādhyāya card, or Mastery Drills to build your SM-2 deck.
            </div>
          )}
        </div>
      )}

      {tab === 'mistakes' && (
        <div className="card stack">
          <div className="row-between">
            <h3>त्रुटि-पुस्तिका (Mistake Notebook)</h3>
            <button
              type="button"
              className="btn btn-sm btn-primary"
              onClick={() => {
                const map = new Map(allQuestions.map((q) => [q.id, q]));
                const qs = mistakes.map((m) => map.get(m.questionId)).filter(Boolean) as typeof allQuestions;
                if (!qs.length) return toast('No reviewable questions in notebook');
                launchExam('Mistake Notebook Re-Drill', qs.slice(0, 30), 0);
              }}
            >
              Re-Drill Mistakes →
            </button>
          </div>
          {!mistakes.length && <p className="muted">No mistakes recorded yet. Wrong answers from Drills or CBT Exams automatically appear here.</p>}
          {mistakes.map((m) => (
            <div key={m.id} className="card-soft stack-sm">
              <div className="row-between">
                <span className="chip chip-soft">{m.domain} · {m.tag}</span>
                <div className="row">
                  <select
                    className="select"
                    style={{ width: 'auto', minHeight: 32, padding: '0.15rem 0.5rem', fontSize: '0.78rem' }}
                    value={m.tag}
                    onChange={async (e) => {
                      await vaultPut('mistakes', { ...m, tag: e.target.value as MistakeEntry['tag'] });
                      await refreshVault();
                    }}
                  >
                    {MISTAKE_TAGS.map((tg) => <option key={tg} value={tg}>{tg}</option>)}
                  </select>
                  <button type="button" className="btn btn-sm" onClick={async () => { await vaultDelete('mistakes', m.id); await refreshVault(); }}>Resolved ✓</button>
                </div>
              </div>
              <div className="serif-verse">
                {hasMathDelimiters(m.stem) || /^[\x00-\x7F\s]+$/.test(m.stem.slice(0, 40))
                  ? <MathText text={m.stem} />
                  : renderScript(m.stem, prefs.script)}
              </div>
              <div className="muted" style={{ fontSize: '0.84rem' }}><MathText text={m.note} /></div>
            </div>
          ))}
        </div>
      )}

      {tab === 'analytics' && (
        <div className="stack">
          <div className="card stack">
            <h3>Domain Accuracy Overview (SVG Chart)</h3>
            {domainAccuracy.length ? (
              <svg viewBox={`0 0 600 ${Math.max(120, domainAccuracy.length * 36 + 24)}`} style={{ width: '100%', height: 'auto' }} role="img" aria-label="Domain Accuracy Bar Chart">
                {domainAccuracy.map((d, i) => {
                  const y = i * 36 + 16;
                  const barW = Math.max(4, (d.pct / 100) * 340);
                  return (
                    <g key={d.domain}>
                      <text x="8" y={y + 16} fontSize="12" fill="currentColor">{d.domain.slice(0, 22)}</text>
                      <rect x="190" y={y + 2} width="340" height="20" rx="8" fill="var(--bg-surface-2)" stroke="var(--border)" />
                      <rect x="190" y={y + 2} width={barW} height="20" rx="8" fill="var(--accent)" />
                      <text x="540" y={y + 16} fontSize="12" fontWeight="700" fill="currentColor">{d.pct}%</text>
                    </g>
                  );
                })}
              </svg>
            ) : (
              <p className="muted">Complete at least one CBT exam to populate domain analytics.</p>
            )}
          </div>
          <div className="card stack">
            <h3>Recent CBT Attempts</h3>
            <div className="table-scroll">
              <table className="data-table">
                <thead><tr><th>Exam</th><th>Score</th><th>Correct / Wrong</th><th>Date</th></tr></thead>
                <tbody>
                  {attempts.map((a) => (
                    <tr key={a.id}>
                      <td>{a.title}</td>
                      <td><strong>{a.score} / {a.maxScore}</strong></td>
                      <td>{a.correct} / {a.wrong}</td>
                      <td>{new Date(a.timestamp).toLocaleDateString()}</td>
                    </tr>
                  ))}
                  {!attempts.length && <tr><td colSpan={4} className="muted">No attempts yet.</td></tr>}
                </tbody>
              </table>
            </div>
          </div>
        </div>
      )}

      {tab === 'cutoff' && (
        <div className="card stack">
          <h3>Estimated Readiness & Target Cutoff Calculator</h3>
          <div className="grid-3">
            <div className="card-soft"><strong>{avgPct}%</strong><div className="muted">Avg Mock Accuracy</div></div>
            <div className="card-soft"><strong>{estOutOf300} / 300</strong><div className="muted">Projected NET-scale Score</div></div>
            <div className="card-soft"><strong>{prefs.targetScore} / 300</strong><div className="muted">Your Target Score</div></div>
          </div>
          <label className="stack-sm" style={{ maxWidth: 320 }}>
            <span className="muted">Adjust Target Score (out of 300)</span>
            <input type="range" min={120} max={280} value={prefs.targetScore} onChange={(e) => updatePrefs({ targetScore: Number(e.target.value) })} />
          </label>
          <p className="muted" style={{ fontSize: '0.86rem' }}>
            {estOutOf300 >= prefs.targetScore
              ? 'Strong trajectory! Focus on timed 100-question mocks and tricky Assertion-Reason items.'
              : `Gap to target: ${Math.max(0, prefs.targetScore - estOutOf300)} marks. Prioritize weak domains from Analytics and daily त्रुटि-पुस्तिका re-drills.`}
          </p>
        </div>
      )}
    </div>
  );
};
