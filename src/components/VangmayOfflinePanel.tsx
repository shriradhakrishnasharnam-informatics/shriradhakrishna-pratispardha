/*
 * Shriradhakrishnasharnam Informatics — Shriradhakrishna Software Ecosystem
 * Copyright (C) 2026 Shriradhakrishnasharnam Informatics
 * Founder: B. R. Shriradhakrishnasharnam
 * SPDX-License-Identifier: AGPL-3.0-or-later
 */

import React, { useEffect, useState } from 'react';
import { useApp } from '../app/AppContext';
import {
  downloadAllVangmay,
  downloadReferenceOnly,
  downloadStotraSangrah,
  getCachedAssetIds,
  VANGMAY_REFERENCE_FILES,
  VANGMAY_STOTRA_FILES,
  VANGMAY_TEXT_FILES,
  type DownloadProgress,
} from '../services/corpusLoader';

export const VangmayOfflinePanel: React.FC = () => {
  const { prefs, refreshVault, toast } = useApp();
  const [cached, setCached] = useState<Set<string>>(new Set());
  const [progress, setProgress] = useState<DownloadProgress | null>(null);

  const refreshCached = async () => {
    setCached(await getCachedAssetIds());
  };

  useEffect(() => {
    void refreshCached();
  }, []);

  const run = async (fn: (cb: (p: DownloadProgress) => void) => Promise<DownloadProgress>, label: string) => {
    try {
      const res = await fn((p) => setProgress({ ...p }));
      await refreshCached();
      await refreshVault();
      toast(`${label}: ${res.done - res.failed.length}/${res.total} cached offline`);
    } catch {
      toast(`${label}: offline or network error`);
    }
  };

  const pct = progress && progress.total > 0 ? Math.round((progress.done / progress.total) * 100) : 0;

  return (
    <section className="card stack">
      <div>
        <h2>वाङ्मय-सन्दर्भ-कोशः — 1-Tap Offline Shriradhakrishna Sanskrit Vangmay</h2>
        <p className="muted">
          Primary source: <code>shriradhakrishnasharnam-informatics/shriradhakrishna-sanskrit-vangmay</code> (97 classical books,
          Aṣṭādhyāyī, Dhātupāṭha, Chhanda, Amarakośa, Apte, Monier-Williams, Stotra Sangrah &amp; Vālmīki Rāmāyaṇa).
        </p>
      </div>

      <div className="row" style={{ flexWrap: 'wrap', gap: '0.5rem' }}>
        <button
          type="button"
          className="btn btn-primary"
          disabled={Boolean(progress?.active)}
          onClick={() => void run((cb) => downloadAllVangmay(prefs.corpusSource, cb), 'All Vangmay')}
        >
          सम्पूर्ण संस्कृत वाङ्मय एवं सन्दर्भ डाउनलोड करें (All Texts + Refs)
        </button>
        <button
          type="button"
          className="btn"
          disabled={Boolean(progress?.active)}
          onClick={() => void run((cb) => downloadReferenceOnly(prefs.corpusSource, cb), 'Reference Files')}
        >
          केवल सन्दर्भ फ़ाइलें डाउनलोड करें (Refs Only)
        </button>
        <button
          type="button"
          className="btn"
          disabled={Boolean(progress?.active)}
          onClick={() => void run((cb) => downloadStotraSangrah(prefs.corpusSource, cb), 'Stotra Sangrah')}
        >
          अध्यात्म-शास्त्र स्तोत्र-संग्रह डाउनलोड करें
        </button>
      </div>

      {progress && (
        <div className="stack" style={{ gap: '0.35rem' }}>
          <div style={{ width: '100%', height: 10, borderRadius: 999, background: 'var(--bg-subtle)', overflow: 'hidden', border: '1px solid var(--border)' }}>
            <div style={{ width: `${pct}%`, height: '100%', background: 'var(--accent)', transition: 'width 0.2s ease' }} />
          </div>
          <small className="muted">
            {progress.done}/{progress.total} ({pct}%) • {(progress.bytesDone / (1024 * 1024)).toFixed(1)} MB — {progress.currentLabel}
            {progress.failed.length > 0 ? ` (${progress.failed.length} failed)` : ''}
          </small>
        </div>
      )}

      <div className="grid-2" style={{ gap: '0.5rem' }}>
        <div className="card" style={{ padding: '0.65rem' }}>
          <strong>Reference Files ({VANGMAY_REFERENCE_FILES.filter((f) => cached.has(f.id)).length}/{VANGMAY_REFERENCE_FILES.length})</strong>
          <div className="muted" style={{ fontSize: '0.82rem' }}>Aṣṭādhyāyī, Chhanda, Dhātu, Amarakośa, Apte (0–2), MW (0–5)</div>
        </div>
        <div className="card" style={{ padding: '0.65rem' }}>
          <strong>Adhyatma &amp; Ramayana ({[...VANGMAY_STOTRA_FILES, ...VANGMAY_TEXT_FILES].filter((f) => cached.has(f.id)).length}/{VANGMAY_STOTRA_FILES.length + VANGMAY_TEXT_FILES.length})</strong>
          <div className="muted" style={{ fontSize: '0.82rem' }}>Stotra Sangrah Parts 1–2 &amp; 7 Valmiki Kāṇḍas</div>
        </div>
      </div>
    </section>
  );
};
