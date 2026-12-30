/*
 * Shriradhakrishnasharnam Informatics — Shriradhakrishna Software Ecosystem
 * Copyright (C) 2026 Shriradhakrishnasharnam Informatics
 * Founder: B. R. Shriradhakrishnasharnam
 * SPDX-License-Identifier: AGPL-3.0-or-later
 */

import React from 'react';
import { useApp } from '../app/AppContext';
import { t } from '../i18n';
import type { DisciplineId, ExamTrack, ThemeId } from '../types/models';

const TRACKS: Array<{ id: ExamTrack; discipline: DisciplineId; label: string }> = [
  { id: 'net-73', discipline: 'sanskrit', label: 'UGC NET Code 73 (Traditional)' },
  { id: 'net-25', discipline: 'sanskrit', label: 'UGC NET Code 25 (General)' },
  { id: 'ap-sanskrit', discipline: 'sanskrit', label: 'Assistant Professor Sanskrit' },
  { id: 'tgt-pgt', discipline: 'sanskrit', label: 'BPSC TRE / State TGT-PGT / STET' },
  { id: 'upsc-opt', discipline: 'sanskrit', label: 'UPSC CSE Sanskrit Optional' },
  { id: 'phd', discipline: 'sanskrit', label: 'Vidyāvāridhi / PhD Scholar' },
  { id: 'csir-net-physics', discipline: 'physics', label: 'CSIR-UGC NET Physics (5,000 Qs)' },
  { id: 'ugc-csir-net-botany', discipline: 'botany', label: 'CSIR-UGC NET Botany (5,000 Qs)' },
  { id: 'ugc-net-cs', discipline: 'computer-science', label: 'UGC NET Code 87 CS (5,000 Qs)' },
];

export const OnboardingSheet: React.FC = () => {
  const { prefs, updatePrefs } = useApp();
  if (prefs.onboarded) return null;

  return (
    <div className="modal-backdrop">
      <div className="modal-card stack" role="dialog" aria-label="Onboarding">
        <div className="row-between">
          <span className="greeting-pill">{t(prefs.lang, 'greeting')}</span>
          <button type="button" className="btn btn-sm" onClick={() => updatePrefs({ onboarded: true })}>{t(prefs.lang, 'skip')}</button>
        </div>
        <h2>{t(prefs.lang, 'onboardingTitle')}</h2>
        <p className="ink-2">{t(prefs.lang, 'onboardingDesc')}</p>

        <div className="stack-sm">
          <strong>Primary Track</strong>
          <div className="grid-2">
            {TRACKS.map((tr) => (
              <button
                key={tr.id}
                type="button"
                className={`btn btn-sm ${prefs.track === tr.id ? 'btn-primary' : ''}`}
                style={{ justifyContent: 'flex-start' }}
                onClick={() => updatePrefs({ track: tr.id, discipline: tr.discipline, studyLang: tr.discipline === 'sanskrit' ? 'sa+hi' : 'en+hi' })}
              >
                {tr.label}
              </button>
            ))}
          </div>
        </div>

        <div className="row-between">
          <div className="row">
            <strong>UI:</strong>
            {(['hi', 'sa', 'en'] as const).map((l) => (
              <button key={l} type="button" className={`chip ${prefs.lang === l ? 'active' : ''}`} onClick={() => updatePrefs({ lang: l })}>
                {l === 'hi' ? 'हिन्दी' : l === 'sa' ? 'संस्कृतम्' : 'EN'}
              </button>
            ))}
          </div>
          <div className="row">
            <strong>Theme:</strong>
            {(['agni', 'parchment', 'indigo', 'emerald', 'grayscale'] as ThemeId[]).map((th) => (
              <button key={th} type="button" className={`chip ${prefs.theme === th ? 'active' : ''}`} onClick={() => updatePrefs({ theme: th })}>
                {th}
              </button>
            ))}
          </div>
        </div>

        <button type="button" className="btn btn-primary" onClick={() => updatePrefs({ onboarded: true })}>
          {t(prefs.lang, 'startLearning')} →
        </button>
      </div>
    </div>
  );
};
