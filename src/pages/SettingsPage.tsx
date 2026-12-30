/*
 * Shriradhakrishnasharnam Informatics — Shriradhakrishna Software Ecosystem
 * Copyright (C) 2026 Shriradhakrishnasharnam Informatics
 * Founder: B. R. Shriradhakrishnasharnam
 * SPDX-License-Identifier: AGPL-3.0-or-later
 */

import React, { useEffect, useState } from 'react';
import { useApp } from '../app/AppContext';
import type { ColorMode, ExamTrack, IconStyle, Lang, Question, ScriptType, ThemeId } from '../types/models';
import { estimateVaultQuota, exportFullBackup, importFullBackup, vaultPut, type FullBackupPayload } from '../services/vault';
import { parseJsonToBook, parseTxtToBook } from '../utils/bookParser';
import { sanitizePlainText } from '../utils/sanitize';
import { VangmayOfflinePanel } from '../components/VangmayOfflinePanel';
import { OfficialChannelIcon } from '../components/Icons';
import { t } from '../i18n';

const THEMES: Array<{ id: ThemeId; name: string; desc: string }> = [
  { id: 'agni', name: 'अग्नि-स्वर्ण (Agni Saffron-Gold)', desc: 'Default warm sanctuary palette' },
  { id: 'parchment', name: 'ताडपत्र (Manuscript Parchment)', desc: 'Low-glare ivory for marathon reading' },
  { id: 'indigo', name: 'नील-आकाश (Royal Indigo-Cyan)', desc: 'Deep scholarly focus' },
  { id: 'emerald', name: 'वन-हरित (Emerald-Forest)', desc: 'Calming botanical balance' },
  { id: 'grayscale', name: 'उच्च-विपर्यास श्याम-श्वेत (High-Contrast Grayscale)', desc: 'Razor-sharp monochrome for 10+ hr sessions' },
];

const ICON_STYLES: Array<{ id: IconStyle; label: string }> = [
  { id: 'filled-gradient', label: 'Filled Gradient' },
  { id: 'duotone-glass', label: 'Soft Duotone Glass' },
  { id: 'gradient-stroke', label: 'Gradient Stroke' },
  { id: 'monochrome', label: 'Clean Monochrome' },
];

export const SettingsPage: React.FC = () => {
  const { prefs, updatePrefs, data, refreshVault, toast } = useApp();
  const [quota, setQuota] = useState({ usage: 0, quota: 0 });
  const [importStatus, setImportStatus] = useState('');

  // Scholar Pack Studio state
  const [qStem, setQStem] = useState('');
  const [qOpts, setQOpts] = useState(['', '', '', '']);
  const [qCorrect, setQCorrect] = useState(0);
  const [qDomain, setQDomain] = useState('vyakarana');
  const [qExp, setQExp] = useState('');
  const [qWork, setQWork] = useState('स्वनिर्मित-सङ्ग्रहः');

  useEffect(() => {
    estimateVaultQuota().then(setQuota);
  }, []);

  const handleBackupExport = async () => {
    const payload = await exportFullBackup();
    const blob = new Blob([JSON.stringify(payload, null, 2)], { type: 'application/json' });
    const a = document.createElement('a');
    a.href = URL.createObjectURL(blob);
    a.download = `shriradhakrishna-pratispardha-backup-${new Date().toISOString().slice(0, 10)}.json`;
    a.click();
    URL.revokeObjectURL(a.href);
    toast('Backup JSON exported!');
  };

  const handleBackupImport = async (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0];
    if (!file) return;
    try {
      const parsed = JSON.parse(await file.text()) as FullBackupPayload;
      const n = await importFullBackup(parsed);
      await refreshVault();
      setImportStatus(`Restored ${n} record(s) into Vault.`);
      toast('Backup restored!');
    } catch (err) {
      setImportStatus(`Import failed: ${err instanceof Error ? err.message : String(err)}`);
    }
    e.target.value = '';
  };

  const handleBookImport = async (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0];
    if (!file) return;
    try {
      const raw = await file.text();
      const baseTitle = file.name.replace(/\.(json|txt)$/i, '');
      const book = file.name.toLowerCase().endsWith('.json')
        ? parseJsonToBook(JSON.parse(raw), `custom-${Date.now().toString(36)}`, baseTitle)
        : parseTxtToBook(raw, baseTitle);
      await vaultPut('books', book);
      await refreshVault();
      setImportStatus(`Imported book "${book.title}" (${book.sections.reduce((s, x) => s + x.entries.length, 0)} entries).`);
      toast('Book added to Library offline!');
    } catch (err) {
      setImportStatus(`Book import failed: ${err instanceof Error ? err.message : String(err)}`);
    }
    e.target.value = '';
  };

  const addCustomQuestion = async () => {
    if (!qStem.trim() || qOpts.some((o) => !o.trim())) {
      toast('Enter stem and all 4 options.');
      return;
    }
    const item: Question = {
      id: `custom-q-${Date.now().toString(36)}`,
      track: [prefs.track],
      domain: qDomain,
      difficulty: 2,
      type: 'mcq',
      stem: sanitizePlainText(qStem, 1000),
      options: qOpts.map((o) => sanitizePlainText(o, 400)),
      correct_index: qCorrect,
      explanation: sanitizePlainText(qExp, 1200) || 'Original scholar-authored question.',
      citation: { work_title: sanitizePlainText(qWork, 120), locus: 'Custom' },
      source_kind: 'original',
      license: 'original-shriradhakrishna-agplv3',
    };
    await vaultPut('customQuestions', item);
    await refreshVault();
    setQStem('');
    setQOpts(['', '', '', '']);
    setQExp('');
    toast('Custom question saved to Vault!');
  };

  const mb = (bytes: number) => (bytes / (1024 * 1024)).toFixed(2);

  return (
    <div className="stack">
      <VangmayOfflinePanel />
      <div className="hero-banner">
        <h2>व्यवस्था एवं दत्तांशः · Settings, Corpus & About</h2>
        <p className="muted">Configure themes, Devanāgarī scale, offline corpus source, custom book/Q&A imports, backups & licenses.</p>
      </div>

      {/* Themes & Typography */}
      <div className="card stack">
        <h3>Appearance, Theme & Icon Style</h3>
        <div className="grid-3">
          {THEMES.map((th) => (
            <button
              key={th.id}
              type="button"
              className={`card-soft stack-sm ${prefs.theme === th.id ? 'chip-accent' : ''}`}
              style={{
                textAlign: 'left',
                borderColor: prefs.theme === th.id ? 'var(--accent)' : 'var(--border)',
                background: prefs.theme === th.id ? 'var(--accent-soft)' : 'var(--bg-surface-2)',
                color: 'var(--ink)',
              }}
              onClick={() => updatePrefs({ theme: th.id })}
            >
              <strong>{th.name}</strong>
              <span className="muted" style={{ fontSize: '0.8rem' }}>{th.desc}</span>
            </button>
          ))}
        </div>

        <div className="grid-3">
          <label className="stack-sm">
            <span className="muted">Color Mode</span>
            <select className="select" value={prefs.colorMode} onChange={(e) => updatePrefs({ colorMode: e.target.value as ColorMode })}>
              <option value="light">Light (दिवालोकः)</option>
              <option value="dark">Dark (रात्रिमोड़)</option>
              <option value="system">System Sync</option>
            </select>
          </label>
          <label className="stack-sm">
            <span className="muted">Icon Style</span>
            <select className="select" value={prefs.iconStyle} onChange={(e) => updatePrefs({ iconStyle: e.target.value as IconStyle })}>
              {ICON_STYLES.map((s) => <option key={s.id} value={s.id}>{s.label}</option>)}
            </select>
          </label>
          <label className="stack-sm">
            <span className="muted">Font Scale: {prefs.fontScale}%</span>
            <input type="range" min={85} max={160} step={5} value={prefs.fontScale} onChange={(e) => updatePrefs({ fontScale: Number(e.target.value) })} />
          </label>
        </div>
      </div>

      {/* Language, Script & Track */}
      <div className="card stack">
        <h3>Language, Script & Exam Track</h3>
        <div className="grid-4">
          <label className="stack-sm">
            <span className="muted">UI Language</span>
            <select className="select" value={prefs.lang} onChange={(e) => updatePrefs({ lang: e.target.value as Lang })}>
              <option value="hi">हिन्दी</option>
              <option value="sa">संस्कृतम्</option>
              <option value="en">English</option>
            </select>
          </label>
          <label className="stack-sm">
            <span className="muted">Primary Script</span>
            <select className="select" value={prefs.script} onChange={(e) => updatePrefs({ script: e.target.value as ScriptType })}>
              <option value="devanagari">देवनागरी (Default)</option>
              <option value="iast">IAST</option>
              <option value="iso15919">ISO-15919</option>
              <option value="slp1">SLP1</option>
              <option value="itrans">ITRANS</option>
            </select>
          </label>
          <label className="stack-sm">
            <span className="muted">Exam Track</span>
            <select className="select" value={prefs.track} onChange={(e) => updatePrefs({ track: e.target.value as ExamTrack })}>
              <option value="net-73">UGC NET Code 73 (Traditional)</option>
              <option value="net-25">UGC NET Code 25 (General)</option>
              <option value="ap-sanskrit">Assistant Professor Sanskrit</option>
              <option value="tgt-pgt">BPSC TRE / TGT-PGT / STET</option>
              <option value="upsc-opt">UPSC CSE Sanskrit Optional</option>
              <option value="phd">Vidyāvāridhi / PhD Scholar</option>
            </select>
          </label>
          <label className="stack-sm">
            <span className="muted">Corpus Loader Source</span>
            <select className="select" value={prefs.corpusSource} onChange={(e) => updatePrefs({ corpusSource: e.target.value as typeof prefs.corpusSource })}>
              <option value="auto">Auto (Local → jsDelivr → Raw)</option>
              <option value="local">Local Bundled Only</option>
              <option value="jsdelivr">jsDelivr CDN</option>
              <option value="raw">GitHub Raw</option>
              <option value="offline">Offline Cache Only</option>
            </select>
          </label>
        </div>
        <label className="row" style={{ fontSize: '0.88rem' }}>
          <input type="checkbox" checked={prefs.stripVedicAccents} onChange={(e) => updatePrefs({ stripVedicAccents: e.target.checked })} />
          Strip Vedic Svara Pitch Accents in Reader & Transliteration
        </label>
      </div>

      {/* Backup, Restore & Custom Book Importer */}
      <div className="card stack">
        <div className="row-between">
          <h3>Personal Vault Backup & Custom Book Importer</h3>
          <span className="muted" style={{ fontSize: '0.82rem' }}>Storage used: {mb(quota.usage)} MB / {mb(quota.quota)} MB</span>
        </div>
        <div className="row">
          <button type="button" className="btn btn-primary" onClick={handleBackupExport}>Export Full Backup (.json)</button>
          <label className="btn">
            Import Backup (.json)
            <input type="file" accept=".json" style={{ display: 'none' }} onChange={handleBackupImport} />
          </label>
          <label className="btn">
            Import Custom Book (.txt / .json)
            <input type="file" accept=".txt,.json" style={{ display: 'none' }} onChange={handleBookImport} />
          </label>
        </div>
        {importStatus && <div className="card-soft">{importStatus}</div>}
      </div>

      {/* Scholar Pack Studio */}
      <div className="card stack">
        <h3>Scholar Pack Studio (Author Custom Offline MCQ)</h3>
        <input className="input" value={qStem} onChange={(e) => setQStem(e.target.value)} placeholder="Question stem…" />
        <div className="grid-2">
          {qOpts.map((v, i) => (
            <input key={i} className="input" value={v} onChange={(e) => setQOpts((p) => p.map((x, j) => (j === i ? e.target.value : x)))} placeholder={`Option ${i + 1}`} />
          ))}
        </div>
        <div className="grid-3">
          <select className="select" value={qCorrect} onChange={(e) => setQCorrect(Number(e.target.value))}>
            <option value={0}>Correct: Option 1</option>
            <option value={1}>Correct: Option 2</option>
            <option value={2}>Correct: Option 3</option>
            <option value={3}>Correct: Option 4</option>
          </select>
          <select className="select" value={qDomain} onChange={(e) => setQDomain(e.target.value)}>
            {data.domains.map((d) => <option key={d.id} value={d.id}>{d.title_sa}</option>)}
          </select>
          <input className="input" value={qWork} onChange={(e) => setQWork(e.target.value)} placeholder="Citation work…" />
        </div>
        <input className="input" value={qExp} onChange={(e) => setQExp(e.target.value)} placeholder="Explanation…" />
        <div><button type="button" className="btn btn-primary btn-sm" onClick={addCustomQuestion}>Save Custom Question to Vault</button></div>
      </div>

      {/* Optional BYOK AI (Strictly Off by Default) */}
      <div className="card stack">
        <h3>Optional BYOK Endpoint (Disabled by Default)</h3>
        <label className="row" style={{ fontSize: '0.88rem' }}>
          <input type="checkbox" checked={prefs.byokEnabled} onChange={(e) => updatePrefs({ byokEnabled: e.target.checked })} />
          Enable optional user-provided OpenAI-compatible API endpoint for Ācārya (keys remain strictly in local browser storage)
        </label>
        {prefs.byokEnabled && (
          <div className="grid-2">
            <input className="input" value={prefs.byokEndpoint} onChange={(e) => updatePrefs({ byokEndpoint: e.target.value })} placeholder="https://api.example.com/v1/chat/completions" />
            <input className="input" type="password" value={prefs.byokKey} onChange={(e) => updatePrefs({ byokKey: e.target.value })} placeholder="API Key (stored locally only)" />
          </div>
        )}
      </div>

      {/* Dual-Logo About & Licenses */}
      <div className="card stack">
        <div className="row" style={{ gap: '0.9rem' }}>
          <img
            src={`${import.meta.env.BASE_URL}assets/shriradhakrishnasharnam-informatics-logo.svg`}
            alt="Shriradhakrishnasharnam Informatics Logo"
            style={{ width: 52, height: 52, borderRadius: 12, border: '1px solid var(--border)' }}
          />
          <div>
            <h3>{t(prefs.lang, 'appName')}</h3>
            <div className="muted">{t(prefs.lang, 'initiativeLine')} · {t(prefs.lang, 'ecosystemLine')}</div>
          </div>
        </div>
        <p style={{ fontSize: '0.9rem' }}>
          <strong>{t(prefs.lang, 'copyright')}</strong><br />
          Licensed under <strong>GNU AGPL-3.0-or-later</strong>. Zero ads, zero tracking, zero login walls, 100% clean-room original &amp; public-domain scholarship.
        </p>
        <div className="row">
          <a className="btn btn-sm" href="https://github.com/shriradhakrishnasharnam-informatics/shriradhakrishna-pratispardha" target="_blank" rel="noreferrer">GitHub Source</a>
          <a className="btn btn-sm" href="https://shriradhakrishnasharnam-informatics.github.io/" target="_blank" rel="noreferrer">Ecosystem Portal</a>
          <a className="btn btn-sm" href="https://shriradhakrishnasharnam-informatics.github.io/shriradhakrishna-sarvam/" target="_blank" rel="noreferrer">Shriradhakrishna Sarvam</a>
          <a className="btn btn-sm" href="https://github.com/shriradhakrishnasharnam/sanskrit-sahitya" target="_blank" rel="noreferrer">sanskrit-sahitya Corpus</a>
        </div>
        <div className="footer-youtube-row">
          <a
            className="footer-channel-link"
            href="https://www.youtube.com/Shriradhakrishnasharnam"
            target="_blank"
            rel="noopener noreferrer"
            aria-label="YouTube — youtube.com/Shriradhakrishnasharnam"
          >
            <OfficialChannelIcon size={22} />
            <span className="footer-channel-name">{t(prefs.lang, 'officialChannel')}</span>
            <span className="footer-channel-sep" aria-hidden="true">·</span>
            <span className="footer-channel-url">youtube.com/Shriradhakrishnasharnam</span>
          </a>
        </div>
      </div>
    </div>
  );
};
