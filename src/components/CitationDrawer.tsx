/*
 * Shriradhakrishnasharnam Informatics — Shriradhakrishna Software Ecosystem
 * Copyright (C) 2026 Shriradhakrishnasharnam Informatics
 * Founder: B. R. Shriradhakrishnasharnam
 * SPDX-License-Identifier: AGPL-3.0-or-later
 */

import React from 'react';
import { useApp } from '../app/AppContext';
import { t } from '../i18n';
import { renderScript } from '../utils/sanskrit/transliterate';

export const CitationDrawer: React.FC = () => {
  const { prefs, citation, citationOpen, closeCitation, addSRSCard, toast } = useApp();

  const body = (
    <div className="stack">
      <div className="row-between">
        <strong style={{ fontFamily: 'var(--font-serif)' }}>{t(prefs.lang, 'citationsTitle')}</strong>
        <button type="button" className="btn btn-sm no-print" onClick={closeCitation}>✕</button>
      </div>
      {!citation ? (
        <p className="muted" style={{ fontSize: '0.86rem' }}>{t(prefs.lang, 'noCitation')}</p>
      ) : (
        <div className="card-soft stack-sm">
          <span className="chip chip-soft">{citation.work_title} · {citation.locus}</span>
          {citation.author && <div className="muted" style={{ fontSize: '0.82rem' }}>{citation.author}</div>}
          {citation.excerpt_sa && (
            <p className="serif-verse">{renderScript(citation.excerpt_sa, prefs.script, prefs.stripVedicAccents)}</p>
          )}
          {citation.tika && <p className="ink-2" style={{ fontSize: '0.86rem' }}>{citation.tika}</p>}
          <div className="row" style={{ marginTop: '0.35rem' }}>
            <button
              type="button"
              className="btn btn-sm"
              onClick={() => {
                navigator.clipboard?.writeText(`${citation.work_title} ${citation.locus}${citation.excerpt_sa ? `\n${citation.excerpt_sa}` : ''}`);
                toast(t(prefs.lang, 'copied'));
              }}
            >
              {t(prefs.lang, 'copy')}
            </button>
            <button
              type="button"
              className="btn btn-sm btn-primary"
              onClick={() =>
                addSRSCard(
                  'kanthapatha',
                  citation.excerpt_sa ?? `${citation.work_title} ${citation.locus}`,
                  `${citation.work_title} · ${citation.locus}`,
                  `${citation.work_title} ${citation.locus}`,
                )
              }
            >
              {t(prefs.lang, 'addSRS')}
            </button>
          </div>
        </div>
      )}
    </div>
  );

  return (
    <>
      <aside className="citation-drawer" aria-label="Pramāṇa-Liṅka Drawer">{body}</aside>
      {citationOpen && (
        <div className="citation-drawer-overlay" onClick={closeCitation}>
          <div className="citation-drawer-sheet" onClick={(e) => e.stopPropagation()}>{body}</div>
        </div>
      )}
    </>
  );
};
