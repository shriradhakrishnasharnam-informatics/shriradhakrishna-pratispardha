/*
 * Shriradhakrishnasharnam Informatics — Shriradhakrishna Software Ecosystem
 * Copyright (C) 2026 Shriradhakrishnasharnam Informatics
 * Founder: B. R. Shriradhakrishnasharnam
 * SPDX-License-Identifier: AGPL-3.0-or-later
 */

import React, { useState } from 'react';
import { useApp } from '../app/AppContext';
import type { DisciplineId, Lang, NavRoute, ScriptType } from '../types/models';
import { t, type DictKey } from '../i18n';
import { Icon, type IconName } from './Icons';
import { ConnectSection } from './ConnectSection';
import { CitationDrawer } from './CitationDrawer';
import { QuickJumpPalette } from './QuickJumpPalette';
import { AudioReciterBar } from './AudioReciterBar';
import { OnboardingSheet } from './OnboardingSheet';
import { exportFullBackup } from '../services/vault';

const NAV_ITEMS: Array<{ route: NavRoute; labelKey: DictKey; icon: IconName }> = [
  { route: 'home', labelKey: 'navHome', icon: 'home' },
  { route: 'subjects', labelKey: 'navSubjects', icon: 'subjects' },
  { route: 'mnemonics', labelKey: 'navMnemonics', icon: 'mnemonic' },
  { route: 'curriculum', labelKey: 'navCurriculum', icon: 'book' },
  { route: 'library', labelKey: 'navLibrary', icon: 'library' },
  { route: 'pyq', labelKey: 'navPyq', icon: 'pyq' },
  { route: 'exam', labelKey: 'navExam', icon: 'exam' },
  { route: 'drills', labelKey: 'navDrills', icon: 'drills' },
  { route: 'tools', labelKey: 'navTools', icon: 'tools' },
  { route: 'dialogues', labelKey: 'navDialogues', icon: 'dialogue' },
  { route: 'atlas', labelKey: 'navAtlas', icon: 'atlas' },
  { route: 'vault', labelKey: 'navVault', icon: 'vault' },
  { route: 'acharya', labelKey: 'navAcharya', icon: 'acharya' },
  { route: 'settings', labelKey: 'navSettings', icon: 'settings' },
];

const PHONE_NAV: Array<{ route: NavRoute; labelKey: DictKey; icon: IconName }> = [
  { route: 'home', labelKey: 'phoneHome', icon: 'home' },
  { route: 'subjects', labelKey: 'phoneCsir', icon: 'subjects' },
  { route: 'pyq', labelKey: 'phonePyq', icon: 'pyq' },
  { route: 'exam', labelKey: 'phoneCbt', icon: 'exam' },
  { route: 'mnemonics', labelKey: 'phoneMemory', icon: 'mnemonic' },
];

export const AppShell: React.FC<{ children: React.ReactNode }> = ({ children }) => {
  const { prefs, updatePrefs, activeDiscipline, setDiscipline, route, navigate, setQuickJumpOpen, toast, toastMsg } = useApp();
  const [railCollapsed, setRailCollapsed] = useState(false);

  const cycleScript = () => {
    const order: ScriptType[] = ['devanagari', 'iast', 'iso15919', 'slp1', 'itrans'];
    const next = order[(order.indexOf(prefs.script) + 1) % order.length];
    updatePrefs({ script: next });
    toast(`Script: ${next.toUpperCase()}`);
  };

  const toggleGrayscale = () => {
    const nextTheme = prefs.theme === 'grayscale' ? 'agni' : 'grayscale';
    updatePrefs({ theme: nextTheme });
    toast(nextTheme === 'grayscale' ? 'High-Contrast Grayscale ON' : 'Agni Saffron-Gold Theme');
  };

  const toggleMode = () => {
    const nextMode = prefs.colorMode === 'dark' ? 'light' : 'dark';
    updatePrefs({ colorMode: nextMode });
  };

  const quickBackup = async () => {
    const payload = await exportFullBackup();
    const blob = new Blob([JSON.stringify(payload, null, 2)], { type: 'application/json' });
    const a = document.createElement('a');
    a.href = URL.createObjectURL(blob);
    a.download = `shriradhakrishna-pratispardha-backup-${new Date().toISOString().slice(0, 10)}.json`;
    a.click();
    URL.revokeObjectURL(a.href);
    toast('Vault backup downloaded!');
  };

  return (
    <div className="app-shell">
      <header className="topbar no-print">
        <button type="button" className="topbar-brand" onClick={() => navigate('home')}>
          <img
            src={`${import.meta.env.BASE_URL}assets/icons/shriradhakrishna-pratispardha-icon.svg`}
            alt="Shriradhakrishna Pratispardha"
          />
          <span className="topbar-brand-title brand-compound">{t(prefs.lang, 'appName')}</span>
        </button>

        <button type="button" className="btn btn-icon hide-xs" onClick={() => setRailCollapsed((v) => !v)} title="Toggle sidebar" aria-label="Toggle sidebar">
          ☰
        </button>

        <button type="button" className="topbar-search-btn" onClick={() => setQuickJumpOpen(true)} aria-label="Quick Jump Search">
          <Icon name="search" size={16} style={prefs.iconStyle} />
          <span className="hide-xs">{t(prefs.lang, 'searchPlaceholder')}</span>
          <span className="mono muted hide-xs" style={{ marginLeft: 'auto', fontSize: '0.72rem' }}>Ctrl+K</span>
        </button>

        <div className="topbar-actions">
          <select
            className="select hide-xs"
            style={{ width: 'auto', minHeight: 38, padding: '0.2rem 0.5rem', fontSize: '0.8rem' }}
            value={activeDiscipline}
            onChange={(e) => {
              const next = e.target.value as DisciplineId;
              setDiscipline(next);
              if (next === 'sanskrit') navigate('home');
              else navigate('subjects', next);
            }}
            aria-label={t(prefs.lang, 'disciplineLabel')}
            title={t(prefs.lang, 'disciplineLabel')}
          >
            <option value="sanskrit">{t(prefs.lang, 'discSanskrit')}</option>
            <option value="physics">{t(prefs.lang, 'discPhysics')}</option>
            <option value="botany">{t(prefs.lang, 'discBotany')}</option>
            <option value="computer-science">{t(prefs.lang, 'discCS')}</option>
          </select>

          <select
            className="select"
            style={{ width: 'auto', minHeight: 38, padding: '0.2rem 0.55rem', fontSize: '0.8rem' }}
            value={prefs.lang}
            onChange={(e) => updatePrefs({ lang: e.target.value as Lang })}
            aria-label="Interface Language"
          >
            <option value="hi">हिन्दी</option>
            <option value="sa">संस्कृतम्</option>
            <option value="en">EN</option>
          </select>

          <button type="button" className="btn btn-sm hide-xs" onClick={cycleScript} title="Cycle Transliteration Script">
            {prefs.script === 'devanagari' ? 'सं↔ā' : prefs.script.toUpperCase()}
          </button>

          <button type="button" className="btn btn-icon" onClick={toggleMode} title="Toggle Light / Dark Mode" aria-label="Toggle Light or Dark Mode">
            <Icon name={prefs.colorMode === 'dark' ? 'sun' : 'moon'} size={18} style={prefs.iconStyle} />
          </button>

          <button
            type="button"
            className="btn btn-icon hide-xs"
            onClick={toggleGrayscale}
            title="Toggle High-Contrast Grayscale Mode"
            aria-label="Toggle Grayscale Mode"
            style={prefs.theme === 'grayscale' ? { borderColor: 'var(--ink)', borderWidth: 2 } : undefined}
          >
            <Icon name="contrast" size={18} style={prefs.iconStyle} />
          </button>

          <button type="button" className="btn btn-icon hide-xs" onClick={quickBackup} title={t(prefs.lang, 'backup')} aria-label="Export Vault Backup">
            <Icon name="backup" size={18} style={prefs.iconStyle} />
          </button>
        </div>
      </header>

      <div className="app-body">
        <nav className={`nav-rail no-print ${railCollapsed ? 'collapsed' : ''}`} aria-label="Primary navigation">
          {NAV_ITEMS.map((item) => (
            <button
              key={item.route}
              type="button"
              className={`nav-btn ${route === item.route ? 'active' : ''}`}
              onClick={() => navigate(item.route)}
              title={t(prefs.lang, item.labelKey)}
            >
              <Icon name={item.icon} size={20} style={prefs.iconStyle} />
              <span className="nav-label">{t(prefs.lang, item.labelKey)}</span>
            </button>
          ))}
        </nav>

        <main className="main-stage">
          <div className="page-wrap">{children}</div>

          <ConnectSection />

          <footer className="app-footer no-print">
            <div className="footer-main-row">
              <div className="footer-org">
                <img
                  src={`${import.meta.env.BASE_URL}assets/shriradhakrishnasharnam-informatics-logo.svg`}
                  alt="Shriradhakrishnasharnam Informatics"
                />
                <div>
                  <div style={{ fontWeight: 700, color: 'var(--ink)' }}>{t(prefs.lang, 'initiativeLine')}</div>
                  <div className="brand-compound">{t(prefs.lang, 'copyright')}</div>
                </div>
              </div>
              <div className="footer-links-row">
                <a href="https://shriradhakrishnasharnam-informatics.github.io/" target="_blank" rel="noreferrer">
                  {t(prefs.lang, 'ecosystemLine')}
                </a>
                <span>·</span>
                <a href="https://shriradhakrishnasharnam-informatics.github.io/shriradhakrishna-sarvam/" target="_blank" rel="noreferrer">
                  Shriradhakrishna Sarvam
                </a>
                <span>·</span>
                <a href="https://github.com/shriradhakrishnasharnam-informatics/shriradhakrishna-pratispardha" target="_blank" rel="noreferrer">
                  {t(prefs.lang, 'sourceCode')}
                </a>
              </div>
            </div>
          </footer>
        </main>

        <CitationDrawer />
      </div>

      <nav className="bottom-bar no-print" aria-label="Mobile navigation">
        {PHONE_NAV.map((item) => (
          <button
            key={item.route}
            type="button"
            className={`bottom-btn ${route === item.route ? 'active' : ''}`}
            onClick={() => navigate(item.route)}
          >
            <Icon name={item.icon} size={20} style={prefs.iconStyle} />
            <span>{t(prefs.lang, item.labelKey)}</span>
          </button>
        ))}
        <button type="button" className={`bottom-btn ${route === 'settings' ? 'active' : ''}`} onClick={() => navigate('settings')}>
          <Icon name="settings" size={20} style={prefs.iconStyle} />
          <span>{t(prefs.lang, 'phoneMore')}</span>
        </button>
      </nav>

      <QuickJumpPalette />
      <AudioReciterBar />
      <OnboardingSheet />

      {toastMsg && (
        <div
          role="status"
          aria-live="polite"
          className="card no-print"
          style={{
            position: 'fixed', bottom: 82, left: '50%', transform: 'translateX(-50%)',
            zIndex: 90, padding: '0.55rem 1.1rem', background: 'var(--ink)', color: 'var(--bg-page)',
            borderColor: 'var(--ink)', fontWeight: 600, fontSize: '0.86rem', boxShadow: 'var(--shadow-lg)',
          }}
        >
          {toastMsg}
        </div>
      )}
    </div>
  );
};
