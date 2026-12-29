/*
 * Shriradhakrishnasharnam Informatics — Shriradhakrishna Software Ecosystem
 * Copyright (C) 2026 Shriradhakrishnasharnam Informatics
 * Founder: B. R. Shriradhakrishnasharnam
 * SPDX-License-Identifier: AGPL-3.0-or-later
 */

import React, { useEffect, useRef, useState } from 'react';
import { useApp } from '../app/AppContext';
import type { NavRoute } from '../types/models';
import type { SearchDoc } from '../workers/searchWorker';

export const QuickJumpPalette: React.FC = () => {
  const { quickJumpOpen, setQuickJumpOpen, searchWorker, navigate } = useApp();
  const [query, setQuery] = useState('');
  const [results, setResults] = useState<SearchDoc[]>([]);
  const inputRef = useRef<HTMLInputElement>(null);

  useEffect(() => {
    if (quickJumpOpen) {
      setTimeout(() => inputRef.current?.focus(), 20);
      searchWorker(query).then(setResults);
    }
  }, [quickJumpOpen, query, searchWorker]);

  if (!quickJumpOpen) return null;

  return (
    <div className="modal-backdrop" onClick={() => setQuickJumpOpen(false)}>
      <div className="modal-card stack" onClick={(e) => e.stopPropagation()} role="dialog" aria-label="Quick Jump Palette">
        <div className="row-between">
          <strong>त्वरित-प्रवेशः (Quick Jump · Ctrl+K)</strong>
          <button type="button" className="btn btn-sm" onClick={() => setQuickJumpOpen(false)}>Esc</button>
        </div>
        <input
          ref={inputRef}
          className="input"
          value={query}
          onChange={(e) => setQuery(e.target.value)}
          placeholder="Search 108 Dhātus, Sūtras (2.3.19), Granthas, Dialogues, Tools…"
        />
        <div className="stack-sm" style={{ maxHeight: 360, overflowY: 'auto' }}>
          {results.length === 0 ? (
            <p className="muted">Type any Sanskrit, IAST, or English keyword to search offline.</p>
          ) : (
            results.map((r) => (
              <button
                key={r.id}
                type="button"
                className="card-soft card-interactive row-between"
                style={{ textAlign: 'left', border: '1px solid var(--border)' }}
                onClick={() => {
                  navigate(r.route as NavRoute, r.refId ?? null);
                  setQuickJumpOpen(false);
                }}
              >
                <div style={{ minWidth: 0 }}>
                  <div style={{ fontWeight: 700, fontFamily: 'var(--font-serif)' }}>{r.title}</div>
                  <div className="muted" style={{ fontSize: '0.8rem' }}>{r.subtitle}</div>
                </div>
                <span className="chip chip-soft">{r.kind}</span>
              </button>
            ))
          )}
        </div>
      </div>
    </div>
  );
};
