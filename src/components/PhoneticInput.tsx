/*
 * Shriradhakrishnasharnam Informatics — Shriradhakrishna Software Ecosystem
 * Copyright (C) 2026 Shriradhakrishnasharnam Informatics
 * Founder: B. R. Shriradhakrishnasharnam
 * SPDX-License-Identifier: AGPL-3.0-or-later
 */

import React, { useState } from 'react';
import { useApp } from '../app/AppContext';
import { PHONETIC_KEYMAP, phoneticToDevanagari } from '../utils/sanskrit/phoneticInput';

export const PhoneticInput: React.FC<{
  value: string;
  onChange: (next: string) => void;
  placeholder?: string;
  multiline?: boolean;
}> = ({ value, onChange, placeholder, multiline = false }) => {
  const { prefs, updatePrefs } = useApp();
  const [raw, setRaw] = useState(value);
  const [showMap, setShowMap] = useState(false);

  const handle = (txt: string) => {
    setRaw(txt);
    onChange(phoneticToDevanagari(txt, prefs.phoneticScheme));
  };

  return (
    <div className="stack-sm">
      <div className="row-between">
        <div className="row">
          <span className="muted" style={{ fontSize: '0.78rem' }}>Phonetic:</span>
          {(['itrans', 'hk', 'iast-phonetic', 'native'] as const).map((sc) => (
            <button
              key={sc}
              type="button"
              className={`chip ${prefs.phoneticScheme === sc ? 'active' : ''}`}
              style={{ minHeight: 28, fontSize: '0.72rem' }}
              onClick={() => updatePrefs({ phoneticScheme: sc })}
            >
              {sc}
            </button>
          ))}
        </div>
        {prefs.phoneticScheme !== 'native' && (
          <button type="button" className="btn btn-sm" onClick={() => setShowMap((v) => !v)}>
            Key-Map {showMap ? '▴' : '▾'}
          </button>
        )}
      </div>
      {showMap && prefs.phoneticScheme !== 'native' && (
        <div className="card-soft grid-3" style={{ fontSize: '0.78rem' }}>
          {PHONETIC_KEYMAP[prefs.phoneticScheme].map((item) => (
            <div key={item.key}><span className="mono">{item.key}</span> → <strong>{item.deva}</strong></div>
          ))}
        </div>
      )}
      {multiline ? (
        <textarea className="textarea" value={raw} onChange={(e) => handle(e.target.value)} placeholder={placeholder} />
      ) : (
        <input className="input" value={raw} onChange={(e) => handle(e.target.value)} placeholder={placeholder} />
      )}
      {prefs.phoneticScheme !== 'native' && raw && (
        <div className="card-soft serif-verse" style={{ fontSize: '0.96rem' }}>
          <span className="muted" style={{ fontSize: '0.74rem', display: 'block' }}>Devanāgarī Output:</span>
          {phoneticToDevanagari(raw, prefs.phoneticScheme)}
        </div>
      )}
    </div>
  );
};
