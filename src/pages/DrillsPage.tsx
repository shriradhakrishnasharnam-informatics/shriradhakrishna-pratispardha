/*
 * Shriradhakrishnasharnam Informatics — Shriradhakrishna Software Ecosystem
 * Copyright (C) 2026 Shriradhakrishnasharnam Informatics
 * Founder: B. R. Shriradhakrishnasharnam
 * SPDX-License-Identifier: AGPL-3.0-or-later
 */

import React, { useMemo, useState } from 'react';
import { useApp } from '../app/AppContext';
import type { Question, QuestionType } from '../types/models';
import { renderScript } from '../utils/sanskrit/transliterate';
import { sanskritIncludes } from '../utils/sanskrit/normalizeSanskrit';
import { vaultPut } from '../services/vault';

type DrillTab = 'all' | 'passage_child' | 'match_list' | 'assertion_reason' | 'pangkti' | 'chronology' | 'tika_compare' | 'vakyashuddhi';

const TABS: Array<{ id: DrillTab; label: string }> = [
  { id: 'all', label: 'All Qs' },
  { id: 'passage_child', label: 'Split Comprehension' },
  { id: 'match_list', label: 'Match-List' },
  { id: 'assertion_reason', label: 'Assertion-Reason' },
  { id: 'pangkti', label: 'Paṅkti / Quote ID' },
  { id: 'chronology', label: 'Chronology' },
  { id: 'tika_compare', label: 'Ṭīkā Compare' },
  { id: 'vakyashuddhi', label: 'Vākya-śuddhi' },
];

export const DrillsPage: React.FC = () => {
  const { allQuestions, data, prefs, openCitation, addSRSCard, refreshVault, launchExam, toast } = useApp();
  const [tab, setTab] = useState<DrillTab>('all');
  const [domain, setDomain] = useState('all');
  const [query, setQuery] = useState('');
  const [picked, setPicked] = useState<Record<string, number>>({});
  const [activePassageId, setActivePassageId] = useState<string | null>(null);

  const filtered = useMemo(() => {
    return allQuestions.filter((q) => {
      if (tab !== 'all' && q.type !== (tab as QuestionType)) return false;
      if (domain !== 'all' && q.domain !== domain) return false;
      if (query && !sanskritIncludes(`${q.stem} ${q.explanation} ${q.citation.work_title}`, query)) return false;
      return true;
    });
  }, [allQuestions, tab, domain, query]);

  const passages = useMemo(() => {
    const map = new Map<string, { id: string; text: string; work: string; questions: Question[] }>();
    for (const q of allQuestions) {
      if (q.type === 'passage_child' && q.passage_id) {
        if (!map.has(q.passage_id)) {
          map.set(q.passage_id, {
            id: q.passage_id,
            text: q.passage_text ?? '',
            work: q.citation.work_title,
            questions: [],
          });
        }
        map.get(q.passage_id)!.questions.push(q);
      }
    }
    return Array.from(map.values());
  }, [allQuestions]);

  const selectedPassage = passages.find((p) => p.id === activePassageId) ?? passages[0] ?? null;

  const choose = async (q: Question, oi: number) => {
    setPicked((prev) => ({ ...prev, [q.id]: oi }));
    if (oi !== q.correct_index) {
      await vaultPut('mistakes', {
        id: `mk-${q.id}`,
        questionId: q.id,
        stem: q.stem,
        domain: q.domain,
        selectedIndex: oi,
        correctIndex: q.correct_index,
        tag: 'स्मृति-दोष',
        note: q.explanation.slice(0, 120),
        timestamp: Date.now(),
      });
      await refreshVault();
    }
  };

  const renderCard = (q: Question) => {
    const sel = picked[q.id];
    const answered = sel !== undefined;
    const isOk = sel === q.correct_index;
    return (
      <div key={q.id} className="card stack-sm">
        <div className="row-between">
          <span className="chip chip-soft">{q.type} · {q.domain} · D{q.difficulty}</span>
          <div className="row">
            <button type="button" className="btn btn-sm" onClick={() => openCitation(q.citation)}>प्रमाणम्</button>
            <button type="button" className="btn btn-sm" onClick={() => addSRSCard('exam', q.stem, q.options[q.correct_index], `${q.citation.work_title} ${q.citation.locus}`, `q-srs-${q.id}`)}>+ SRS</button>
          </div>
        </div>
        <div className="serif-verse">{renderScript(q.stem, prefs.script, prefs.stripVedicAccents)}</div>
        {q.list_a && q.list_b && (
          <div className="table-scroll">
            <table className="data-table">
              <thead><tr><th>सूची-I</th><th>सूची-II</th></tr></thead>
              <tbody>
                {q.list_a.map((a, i) => <tr key={i}><td>{a}</td><td>{q.list_b?.[i] ?? ''}</td></tr>)}
              </tbody>
            </table>
          </div>
        )}
        {q.statements && (
          <div className="card-soft stack-sm">
            {q.statements.map((st, i) => <div key={i}>{st}</div>)}
          </div>
        )}
        <div className="grid-2">
          {q.options.map((opt, oi) => (
            <button
              key={oi}
              type="button"
              className={`btn ${answered && oi === q.correct_index ? 'btn-primary' : ''}`}
              style={{
                justifyContent: 'flex-start',
                textAlign: 'left',
                borderRadius: 'var(--radius-md)',
                borderColor: answered && sel === oi && !isOk ? 'var(--err)' : undefined,
              }}
              onClick={() => choose(q, oi)}
            >
              {renderScript(opt, prefs.script, prefs.stripVedicAccents)}
            </button>
          ))}
        </div>
        {answered && (
          <div className="card-soft stack-sm" style={{ borderLeft: `4px solid ${isOk ? 'var(--ok)' : 'var(--err)'}` }}>
            <strong>
              {isOk
                ? (prefs.lang === 'hi' ? '✓ जय श्रीराधाकृष्ण! साधु (सही उत्तर)' : prefs.lang === 'sa' ? '✓ जय श्रीराधाकृष्णः! साधु (सम्यक्)' : '✓ Jai Shriradhakrishna! साधु! Correct')
                : (prefs.lang === 'hi' ? '✗ श्रीराधाकृष्ण — पुनश्चिन्तयतु (त्रुटि-पुस्तिका में जोड़ा गया)' : prefs.lang === 'sa' ? '✗ श्रीराधाकृष्णः — पुनश्चिन्तयतु (त्रुटि-पुस्तिकायां योजितम्)' : '✗ Shriradhakrishna — पुनश्चिन्तयतु (Added to त्रुटि-पुस्तिका)')}
            </strong>
            <p style={{ fontSize: '0.88rem' }}>{q.explanation}</p>
            <span className="muted" style={{ fontSize: '0.8rem' }}>{q.citation.work_title} · {q.citation.locus}</span>
          </div>
        )}
      </div>
    );
  };

  return (
    <div className="stack">
      <div className="hero-banner row-between">
        <div>
          <h2>अभ्यास-शिविरम् · Mastery Drills</h2>
          <p className="muted">Targeted interactive practice across all competitive Sanskrit question formats — zero fake questions, every item citation-linked.</p>
        </div>
        <button
          type="button"
          className="btn btn-primary btn-sm"
          onClick={() => {
            if (!filtered.length) return toast('No matching questions');
            launchExam(`Drill: ${tab}`, filtered.slice(0, 25), 0);
          }}
        >
          Run as Timed CBT →
        </button>
      </div>

      <div className="row">
        {TABS.map((t) => (
          <button key={t.id} type="button" className={`chip ${tab === t.id ? 'active' : ''}`} onClick={() => setTab(t.id)}>
            {t.label}
          </button>
        ))}
      </div>

      {tab === 'passage_child' && selectedPassage ? (
        <div className="stack">
          <div className="row">
            {passages.map((p, i) => (
              <button key={p.id} type="button" className={`chip ${selectedPassage.id === p.id ? 'active' : ''}`} onClick={() => setActivePassageId(p.id)}>
                Passage {i + 1} · {p.work}
              </button>
            ))}
          </div>
          <div className="split-lab">
            <div className="card sticky-passage stack-sm">
              <span className="chip chip-soft">{selectedPassage.work}</span>
              <p className="serif-verse">{renderScript(selectedPassage.text, prefs.script, prefs.stripVedicAccents)}</p>
            </div>
            <div className="stack">
              {selectedPassage.questions.map(renderCard)}
            </div>
          </div>
        </div>
      ) : (
        <>
          <div className="card row">
            <input
              className="input"
              style={{ flex: 1, minWidth: 200 }}
              value={query}
              onChange={(e) => setQuery(e.target.value)}
              placeholder="Filter drills (Sanskrit / IAST / English)…"
            />
            <select className="select" style={{ width: 'auto' }} value={domain} onChange={(e) => setDomain(e.target.value)}>
              <option value="all">All Domains</option>
              {data.domains.map((d) => <option key={d.id} value={d.id}>{d.title_sa}</option>)}
            </select>
            <span className="muted" style={{ fontSize: '0.84rem' }}>{filtered.length} Qs</span>
          </div>
          <div className="stack">
            {filtered.slice(0, 40).map(renderCard)}
            {filtered.length > 40 && (
              <div className="card-soft muted">Showing first 40 of {filtered.length}. Filter by domain or launch as a Timed CBT to drill more.</div>
            )}
            {!filtered.length && <div className="card muted">No questions match this filter.</div>}
          </div>
        </>
      )}
    </div>
  );
};
