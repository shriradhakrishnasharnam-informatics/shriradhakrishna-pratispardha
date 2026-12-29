/*
 * Shriradhakrishnasharnam Informatics — Shriradhakrishna Software Ecosystem
 * Copyright (C) 2026 Shriradhakrishnasharnam Informatics
 * Founder: B. R. Shriradhakrishnasharnam
 * SPDX-License-Identifier: AGPL-3.0-or-later
 */

import React, { useMemo, useState } from 'react';
import { useApp } from '../app/AppContext';
import type { LineageNode } from '../types/models';
import { sanskritIncludes } from '../utils/sanskrit/normalizeSanskrit';

const TreeBranch: React.FC<{ node: LineageNode; depth?: number }> = ({ node, depth = 0 }) => (
  <div style={{ marginLeft: depth * 18, borderLeft: depth > 0 ? '2px solid var(--border-strong)' : 'none', paddingLeft: depth > 0 ? '0.75rem' : 0, marginTop: '0.45rem' }}>
    <div className="card-soft" style={{ padding: '0.55rem 0.75rem' }}>
      <strong>{node.label}</strong>
      {node.period && <span className="chip chip-soft mono" style={{ marginLeft: '0.45rem', minHeight: 24, fontSize: '0.72rem' }}>{node.period}</span>}
      {node.work && <div className="muted" style={{ fontSize: '0.82rem' }}>{node.work}</div>}
    </div>
    {node.children?.map((ch) => <TreeBranch key={ch.id} node={ch} depth={depth + 1} />)}
  </div>
);

export const SwadhyayaAtlasPage: React.FC = () => {
  const { data, prefs, routeParam, addSRSCard } = useApp();
  const [tab, setTab] = useState<'guides' | 'sheets' | 'lineages'>('guides');
  const [domain, setDomain] = useState('all');
  const [query, setQuery] = useState('');
  const [revealIds, setRevealIds] = useState<Set<string>>(new Set());
  const [activeSheetId, setActiveSheetId] = useState<string | null>(null);
  const [activeTreeId, setActiveTreeId] = useState<string | null>(null);

  const filteredGuides = useMemo(() => {
    return data.guides.filter((g) => {
      if (domain !== 'all' && g.domain !== domain) return false;
      if (query && !sanskritIncludes(`${g.title_sa} ${g.title_en} ${g.summary_en} ${g.summary_hi}`, query)) return false;
      return true;
    });
  }, [data.guides, domain, query]);

  const highlightedGuide = routeParam ? data.guides.find((g) => g.id === routeParam) : null;
  const activeSheet = data.cheatSheets.find((s) => s.id === activeSheetId) ?? data.cheatSheets[0] ?? null;
  const activeTree = data.lineages.find((l) => l.id === activeTreeId) ?? data.lineages[0] ?? null;

  return (
    <div className="stack">
      <div className="hero-banner row-between">
        <div>
          <h2>स्वाध्याय-एटलस · Study Atlas</h2>
          <p className="muted">{data.guides.length} Topic Guides · {data.cheatSheets.length} A4 Print-Ready Cheat Sheets · {data.lineages.length} Interactive Lineage Trees.</p>
        </div>
        <div className="row no-print">
          <button type="button" className={`chip ${tab === 'guides' ? 'active' : ''}`} onClick={() => setTab('guides')}>Topic Guides ({data.guides.length})</button>
          <button type="button" className={`chip ${tab === 'sheets' ? 'active' : ''}`} onClick={() => setTab('sheets')}>A4 Cheat Sheets ({data.cheatSheets.length})</button>
          <button type="button" className={`chip ${tab === 'lineages' ? 'active' : ''}`} onClick={() => setTab('lineages')}>Lineage Trees ({data.lineages.length})</button>
        </div>
      </div>

      {tab === 'guides' && (
        <div className="stack">
          <div className="card row no-print">
            <input className="input" style={{ flex: 1, minWidth: 200 }} value={query} onChange={(e) => setQuery(e.target.value)} placeholder="Search guides…" />
            <select className="select" style={{ width: 'auto' }} value={domain} onChange={(e) => setDomain(e.target.value)}>
              <option value="all">All Domains</option>
              {data.domains.map((d) => <option key={d.id} value={d.id}>{d.title_sa}</option>)}
            </select>
          </div>
          {highlightedGuide && (
            <div className="card stack-sm" style={{ borderColor: 'var(--accent)' }}>
              <span className="chip chip-accent">Selected Guide</span>
              <h3>{highlightedGuide.title_sa} — {highlightedGuide.title_en}</h3>
              <p>{prefs.lang === 'en' ? highlightedGuide.summary_en : highlightedGuide.summary_hi}</p>
            </div>
          )}
          <div className="grid-2">
            {filteredGuides.map((g) => {
              const shown = revealIds.has(g.id);
              return (
                <div key={g.id} className="card stack-sm">
                  <div className="row-between">
                    <span className="chip chip-soft">{g.domain}</span>
                    <button type="button" className="btn btn-sm" onClick={() => addSRSCard('grammar', g.title_sa, g.self_check.a, g.citation)}>+ SRS</button>
                  </div>
                  <h3>{g.title_sa}</h3>
                  <div className="muted" style={{ fontSize: '0.84rem' }}>{g.title_en}</div>
                  <p style={{ fontSize: '0.9rem' }}>{prefs.lang === 'en' ? g.summary_en : g.summary_hi}</p>
                  <ul style={{ margin: 0, paddingLeft: '1.15rem', fontSize: '0.86rem' }}>
                    {g.key_points.map((pt, i) => <li key={i}>{pt}</li>)}
                  </ul>
                  {g.table && (
                    <div className="table-scroll">
                      <table className="data-table">
                        <thead><tr>{g.table.headers.map((h) => <th key={h}>{h}</th>)}</tr></thead>
                        <tbody>{g.table.rows.map((r, i) => <tr key={i}>{r.map((c, j) => <td key={j}>{c}</td>)}</tr>)}</tbody>
                      </table>
                    </div>
                  )}
                  <div className="card-soft stack-sm">
                    <strong style={{ fontSize: '0.84rem' }}>Self-Check: {g.self_check.q}</strong>
                    {shown ? (
                      <div style={{ fontSize: '0.85rem' }}><strong>✓</strong> {g.self_check.a}</div>
                    ) : (
                      <button type="button" className="btn btn-sm" style={{ alignSelf: 'flex-start' }} onClick={() => setRevealIds((p) => new Set(p).add(g.id))}>Reveal Answer</button>
                    )}
                  </div>
                  <div className="muted" style={{ fontSize: '0.78rem' }}>प्रमाणम्: {g.citation}</div>
                </div>
              );
            })}
          </div>
        </div>
      )}

      {tab === 'sheets' && activeSheet && (
        <div className="stack">
          <div className="row-between no-print">
            <div className="row">
              {data.cheatSheets.map((s) => (
                <button key={s.id} type="button" className={`chip ${activeSheet.id === s.id ? 'active' : ''}`} onClick={() => setActiveSheetId(s.id)}>
                  #{s.number} {s.title_sa}
                </button>
              ))}
            </div>
            <button type="button" className="btn btn-primary btn-sm" onClick={() => window.print()}>Print A4 Sheet</button>
          </div>
          <div className="card stack print-sheet">
            <div className="row-between">
              <div>
                <h2>#{activeSheet.number} · {activeSheet.title_sa}</h2>
                <p className="muted">{activeSheet.title_en} · Shriradhakrishna Pratispardha</p>
              </div>
              <span className="chip chip-soft">{activeSheet.domain}</span>
            </div>
            {activeSheet.sections.map((sec) => (
              <div key={sec.heading} className="stack-sm">
                <h4>{sec.heading}</h4>
                <div className="table-scroll">
                  <table className="data-table">
                    <tbody>
                      {sec.rows.map((r, i) => <tr key={i}><th>{r[0]}</th><td>{r[1]}</td><td>{r[2]}</td></tr>)}
                    </tbody>
                  </table>
                </div>
              </div>
            ))}
          </div>
        </div>
      )}

      {tab === 'lineages' && activeTree && (
        <div className="stack">
          <div className="row no-print">
            {data.lineages.map((l) => (
              <button key={l.id} type="button" className={`chip ${activeTree.id === l.id ? 'active' : ''}`} onClick={() => setActiveTreeId(l.id)}>
                {l.title_sa}
              </button>
            ))}
          </div>
          <div className="card stack">
            <h3>{activeTree.title_sa} — {activeTree.title_en}</h3>
            <p className="muted">{activeTree.description}</p>
            <TreeBranch node={activeTree.root} />
          </div>
        </div>
      )}
    </div>
  );
};
