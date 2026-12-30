/*
 * Shriradhakrishnasharnam Informatics — Shriradhakrishna Software Ecosystem
 * Copyright (C) 2026 Shriradhakrishnasharnam Informatics
 * Founder: B. R. Shriradhakrishnasharnam
 * SPDX-License-Identifier: AGPL-3.0-or-later
 */

import React from 'react';
import { AppProvider, useApp } from './app/AppContext';
import { AppShell } from './components/AppShell';
import { HomePage } from './pages/HomePage';
import { CurriculumPage } from './pages/CurriculumPage';
import { LibraryPage } from './pages/LibraryPage';
import { PyqPage } from './pages/PyqPage';
import { ExamArenaPage } from './pages/ExamArenaPage';
import { DrillsPage } from './pages/DrillsPage';
import { SubjectsPage } from './pages/SubjectsPage';
import { MnemonicVaultPage } from './pages/MnemonicVaultPage';
import { ToolsPage } from './pages/ToolsPage';
import { DialoguesThesisPage } from './pages/DialoguesThesisPage';
import { SwadhyayaAtlasPage } from './pages/SwadhyayaAtlasPage';
import { VaultPage } from './pages/VaultPage';
import { AcharyaPage } from './pages/AcharyaPage';
import { SettingsPage } from './pages/SettingsPage';

const ActiveRoute: React.FC = () => {
  const { route, loading, error } = useApp();

  if (loading) {
    return (
      <div className="card stack" style={{ alignItems: 'center', padding: '3rem 1.25rem', textAlign: 'center' }}>
        <img
          src={`${import.meta.env.BASE_URL}assets/icons/shriradhakrishna-pratispardha-logo.svg`}
          alt="Shriradhakrishna Pratispardha"
          style={{ width: 64, height: 64, borderRadius: 16 }}
        />
        <h2 className="brand-compound">जय श्रीराधाकृष्णः</h2>
        <p className="muted">Loading offline Sanskrit library, 108 Dhātus, 41 PYQ papers &amp; CSIR-UGC NET Science/CS Hub (15,000 Qs on demand)…</p>
      </div>
    );
  }

  if (error) {
    return (
      <div className="card stack" style={{ borderColor: 'var(--err)' }}>
        <h2>Shriradhakrishna — Offline Pack Load Error</h2>
        <p className="muted">{error}</p>
        <button type="button" className="btn btn-primary" style={{ alignSelf: 'flex-start' }} onClick={() => window.location.reload()}>
          Reload Sanctuary
        </button>
      </div>
    );
  }

  switch (route) {
    case 'home': return <HomePage />;
    case 'curriculum': return <CurriculumPage />;
    case 'library': return <LibraryPage />;
    case 'pyq': return <PyqPage />;
    case 'exam': return <ExamArenaPage />;
    case 'drills': return <DrillsPage />;
    case 'subjects': return <SubjectsPage />;
    case 'mnemonics': return <MnemonicVaultPage />;
    case 'tools': return <ToolsPage />;
    case 'dialogues': return <DialoguesThesisPage />;
    case 'atlas': return <SwadhyayaAtlasPage />;
    case 'vault': return <VaultPage />;
    case 'acharya': return <AcharyaPage />;
    case 'settings': return <SettingsPage />;
    default: return <HomePage />;
  }
};

export const App: React.FC = () => (
  <AppProvider>
    <AppShell>
      <ActiveRoute />
    </AppShell>
  </AppProvider>
);

export default App;
