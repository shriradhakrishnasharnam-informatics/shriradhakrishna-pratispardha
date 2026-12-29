/*
 * Shriradhakrishnasharnam Informatics — Shriradhakrishna Software Ecosystem
 * Copyright (C) 2026 Shriradhakrishnasharnam Informatics
 * Founder: B. R. Shriradhakrishnasharnam
 * SPDX-License-Identifier: AGPL-3.0-or-later
 */

import React, { useMemo, useState } from 'react';
import { useApp } from '../app/AppContext';
import { t } from '../i18n';

export const DialoguesThesisPage: React.FC = () => {
  const { data, prefs, sendToLekhani, toast } = useApp();
  const [tab, setTab] = useState<'dialogues' | 'thesis'>('dialogues');
  const [dlgIdx, setDlgIdx] = useState(0);
  const [tfSearch, setTfSearch] = useState('');
  const [tfCat, setTfCat] = useState('all');

  const active = data.dialogues[dlgIdx];
  const cats = useMemo(() => ['all', ...Array.from(new Set(data.thesisFrames.map((f) => f.category)))], [data.thesisFrames]);
  const frames = useMemo(
    () =>
      data.thesisFrames.filter(
        (f) =>
          (tfCat === 'all' || f.category === tfCat) &&
          (!tfSearch.trim() || `${f.sa} ${f.hi} ${f.en} ${f.category}`.toLowerCase().includes(tfSearch.toLowerCase())),
      ),
    [data.thesisFrames, tfCat, tfSearch],
  );

  return (
    <div className="stack">
      <div className="row-between">
        <h1>संवाद एवं शोधलेखन-मञ्चः</h1>
        <div className="row">
          <button type="button" className={`chip ${tab === 'dialogues' ? 'active' : ''}`} onClick={() => setTab('dialogues')}>15 Dialogues</button>
          <button type="button" className={`chip ${tab === 'thesis' ? 'active' : ''}`} onClick={() => setTab('thesis')}>96 Thesis Frames</button>
        </div>
      </div>

      {tab === 'dialogues' && active && (
        <div className="stack">
          <div className="row">
            {data.dialogues.map((d, i) => (
              <button key={d.id} type="button" className={`chip ${i === dlgIdx ? 'active' : ''}`} onClick={() => setDlgIdx(i)}>
                {i + 1}. {d.title_sa.split('-')[0]}
              </button>
            ))}
          </div>
          <section className="card stack">
            <div className="row-between">
              <div>
                <h2>{active.title_sa}</h2>
                <p className="muted">{active.title_en} · {active.group}</p>
              </div>
              <div className="row">
                <button
                  type="button"
                  className="btn btn-sm"
                  onClick={() => {
                    navigator.clipboard?.writeText(active.turns.map((u) => `${u.speaker}: ${u.sa}`).join('\n'));
                    toast(t(prefs.lang, 'copied'));
                  }}
                >
                  Copy Dialogue
                </button>
                <button
                  type="button"
                  className="btn btn-sm btn-primary"
                  onClick={() => sendToLekhani(`# ${active.title_sa}\n\n` + active.turns.map((u) => `**${u.speaker}:** ${u.sa}\n${u.en}`).join('\n\n'))}
                >
                  Open in लेखनी →
                </button>
              </div>
            </div>
            <div className="grid-4">
              {active.vocabulary.map((v, vi) => (
                <div key={vi} className="card-soft">
                  <strong>{v.term}</strong>
                  <div className="muted" style={{ fontSize: '0.78rem' }}>{v.root_note}</div>
                  <div style={{ fontSize: '0.82rem' }}>{v.meaning_hi} / {v.meaning_en}</div>
                </div>
              ))}
            </div>
            <div className="stack-sm">
              {active.turns.map((u, ui) => (
                <div key={ui} className="card-soft stack-sm">
                  <div className="row-between">
                    <span className="chip chip-soft">{u.speaker}</span>
                    <div className="row">{u.sutras.map((s) => <span key={s} className="chip chip-secondary">पा. {s}</span>)}</div>
                  </div>
                  <p className="serif-verse">{u.sa}</p>
                  <p className="ink-2" style={{ fontSize: '0.88rem' }}>{prefs.lang === 'en' ? u.en : u.hi}</p>
                  <div className="muted" style={{ fontSize: '0.8rem' }}>{u.grammar_note}</div>
                </div>
              ))}
            </div>
          </section>
        </div>
      )}

      {tab === 'thesis' && (
        <section className="card stack">
          <div className="row-between">
            <input className="input" style={{ maxWidth: 340 }} value={tfSearch} onChange={(e) => setTfSearch(e.target.value)} placeholder="Search thesis frames (SA / HI / EN)…" />
            <span className="chip chip-soft">{frames.length} / {data.thesisFrames.length}</span>
          </div>
          <div className="row">
            {cats.map((c) => (
              <button key={c} type="button" className={`chip ${tfCat === c ? 'active' : ''}`} onClick={() => setTfCat(c)}>{c}</button>
            ))}
          </div>
          <div className="grid-2">
            {frames.map((f) => (
              <div key={f.id} className="card-soft stack-sm">
                <span className="chip chip-secondary" style={{ alignSelf: 'flex-start' }}>{f.category}</span>
                <p className="serif-verse">{f.sa}</p>
                <p className="muted" style={{ fontSize: '0.84rem' }}>{f.hi}</p>
                <div className="row">
                  <button type="button" className="btn btn-sm" onClick={() => { navigator.clipboard?.writeText(f.sa); toast(t(prefs.lang, 'copied')); }}>Copy</button>
                  <button type="button" className="btn btn-sm btn-primary" onClick={() => sendToLekhani(f.sa)}>Insert in लेखनी</button>
                </div>
              </div>
            ))}
          </div>
        </section>
      )}
    </div>
  );
};
