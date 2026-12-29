/*
 * Shriradhakrishnasharnam Informatics — Shriradhakrishna Software Ecosystem
 * Copyright (C) 2026 Shriradhakrishnasharnam Informatics
 * Founder: B. R. Shriradhakrishnasharnam
 * SPDX-License-Identifier: AGPL-3.0-or-later
 */

import React from 'react';
import { useApp } from '../app/AppContext';
import { t } from '../i18n';
import type { ExamTrack, ThemeId } from '../types/models';

const TRACKS: Array<{ id: ExamTrack; label: string }> = [
  { id: 'net-73', label: 'UGC NET Code 73 (Traditional)' },
  { id: 'net-25', label: 'UGC NET Code 25 (General)' },
  { id: 'ap-sanskrit', label: 'Assistant Professor Sanskrit' },
  { id: 'tgt-pgt', label: 'BPSC TRE / State TGT-PGT / STET' },
  { id: 'upsc-opt', label: 'UPSC CSE Sanskrit Optional' },
  { id: 'phd', label: 'Vidyāvāridhi / PhD Scholar' },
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
                onClick={() => updatePrefs({ track: tr.id })}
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
