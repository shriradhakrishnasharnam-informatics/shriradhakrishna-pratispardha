/*
 * Shriradhakrishnasharnam Informatics — Shriradhakrishna Software Ecosystem
 * Copyright (C) 2026 Shriradhakrishnasharnam Informatics
 * Founder: B. R. Shriradhakrishnasharnam
 * SPDX-License-Identifier: AGPL-3.0-or-later
 */

import React, { useCallback, useEffect, useMemo, useState } from 'react';
import { useApp } from '../app/AppContext';
import type {
  Question,
  SubjectCheatSheet,
  SubjectId,
  SubjectManifest,
  SubjectStudyGuide,
  SubjectUnitMeta,
} from '../types/models';
import {
  downloadFullSubjectPack,
  formatMB,
  getCachedUnitFiles,
  loadAllCachedQuestionsForSubject,
  loadSubjectCheatsheets,
  loadSubjectManifest,
  loadSubjectMnemonics,
  loadSubjectStudyGuides,
  loadSubjectUnit,
  removeCachedSubjectUnit,
  removeFullSubjectPack,
  SUBJECT_IDS,
  type SubjectDownloadProgress,
} from '../services/subjectLoader';
import { estimateVaultQuota } from '../services/vault';
import { Icon, type IconName } from '../components/Icons';
import { MathText } from '../components/MathText';
import type { SearchDoc } from '../workers/searchWorker';

const SUBJECT_META: Record<SubjectId, { labelEn: string; labelHi: string; labelSa: string; icon: IconName; examTag: string }> = {
  physics: {
    labelEn: 'Physics',
    labelHi: 'भौतिक विज्ञान',
    labelSa: 'भौतिकविज्ञानम्',
    icon: 'atom',
    examTag: 'CSIR-UGC NET Physical Sciences',
  },
  botany: {
    labelEn: 'Botany',
    labelHi: 'वनस्पति विज्ञान',
    labelSa: 'वनस्पतिविज्ञानम्',
    icon: 'leaf',
    examTag: 'CSIR-UGC NET Life Sciences (Botany)',
  },
  'computer-science': {
    labelEn: 'Computer Science',
    labelHi: 'कम्प्यूटर विज्ञान',
    labelSa: 'सङ्गणकविज्ञानम्',
    icon: 'cpu',
    examTag: 'UGC NET Code 87 & CSIR/GATE CS',
  },
};

const PAGE_SIZE = 25;

export const SubjectsPage: React.FC = () => {
  const {
    prefs,
    activeDiscipline,
    setDiscipline,
    routeParam,
    navigate,
    launchExam,
    addSRSCard,
    openCitation,
    appendSearchDocs,
    toast,
  } = useApp();

  const initialSubject: SubjectId = (() => {
    if (routeParam) {
      const head = routeParam.split(':')[0] as SubjectId;
      if (SUBJECT_IDS.includes(head)) return head;
    }
    if (activeDiscipline !== 'sanskrit' && SUBJECT_IDS.includes(activeDiscipline)) {
      return activeDiscipline;
    }
    return 'physics';
  })();

  const [subject, setSubject] = useState<SubjectId>(initialSubject);
  const [subTab, setSubTab] = useState<'packs' | 'guides' | 'practice' | 'cheatsheets'>('packs');
  const [manifests, setManifests] = useState<Partial<Record<SubjectId, SubjectManifest>>>({});
  const [cachedBySubject, setCachedBySubject] = useState<Record<SubjectId, Set<string>>>({
    physics: new Set(),
    botany: new Set(),
    'computer-science': new Set(),
  });
  const [quota, setQuota] = useState<{ usage: number; quota: number }>({ usage: 0, quota: 0 });
  const [progress, setProgress] = useState<SubjectDownloadProgress | null>(null);
  const [loadingManifest, setLoadingManifest] = useState(false);
  const [busyUnit, setBusyUnit] = useState<string | null>(null);
  const [error, setError] = useState<string | null>(null);

  // Study Guides state
  const [guides, setGuides] = useState<SubjectStudyGuide[]>([]);
  const [selectedGuideIdx, setSelectedGuideIdx] = useState(0);
  const [loadingGuides, setLoadingGuides] = useState(false);

  // Cheat Sheets state
  const [cheatsheets, setCheatsheets] = useState<SubjectCheatSheet[]>([]);
  const [activeSheetIdx, setActiveSheetIdx] = useState(0);
  const [loadingSheets, setLoadingSheets] = useState(false);

  // Practice Unit Qs state
  const [selectedUnitFile, setSelectedUnitFile] = useState<string>('');
  const [unitQuestions, setUnitQuestions] = useState<Question[]>([]);
  const [loadingUnit, setLoadingUnit] = useState(false);
  const [qSearch, setQSearch] = useState('');
  const [qSection, setQSection] = useState<string>('all');
  const [qDifficulty, setQDifficulty] = useState<string>('all');
  const [qType, setQType] = useState<string>('all');
  const [qPage, setQPage] = useState(1);
  const [picked, setPicked] = useState<Record<string, number>>({});
  const [revealed, setRevealed] = useState<Set<string>>(new Set());

  const activeManifest = manifests[subject] ?? null;

  const refreshQuotaAndCaches = useCallback(async () => {
    const [p, b, c, q] = await Promise.all([
      getCachedUnitFiles('physics'),
      getCachedUnitFiles('botany'),
      getCachedUnitFiles('computer-science'),
      estimateVaultQuota(),
    ]);
    setCachedBySubject({ physics: p, botany: b, 'computer-science': c });
    setQuota(q);
  }, []);

  useEffect(() => {
    let cancelled = false;
    setLoadingManifest(true);
    setError(null);
    Promise.all(SUBJECT_IDS.map((s) => loadSubjectManifest(s).then((m) => [s, m] as const)))
      .then((entries) => {
        if (cancelled) return;
        const map: Partial<Record<SubjectId, SubjectManifest>> = {};
        for (const [s, m] of entries) map[s] = m;
        setManifests(map);
      })
      .catch((e) => {
        if (!cancelled) setError(e instanceof Error ? e.message : String(e));
      })
      .finally(() => {
        if (!cancelled) setLoadingManifest(false);
      });
    refreshQuotaAndCaches();
    return () => { cancelled = true; };
  }, [refreshQuotaAndCaches]);

  // Handle deep links via routeParam (e.g. physics:unit-03.json or botany:guide:2)
  useEffect(() => {
    if (!routeParam) return;
    const parts = routeParam.split(':');
    const s = parts[0] as SubjectId;
    if (SUBJECT_IDS.includes(s)) {
      setSubject(s);
      if (parts[1] === 'guide') {
        setSubTab('guides');
        const idx = Math.max(0, Number(parts[2] ?? 1) - 1);
        setSelectedGuideIdx(idx);
      } else if (parts[1] === 'cheatsheet') {
        setSubTab('cheatsheets');
        setActiveSheetIdx(Math.max(0, Number(parts[2] ?? 1) - 1));
      } else if (parts[1]?.endsWith('.json')) {
        setSelectedUnitFile(parts[1]);
        setSubTab('practice');
      }
    }
  }, [routeParam]);

  // Keep local subject tab synced when user switches global discipline
  useEffect(() => {
    if (activeDiscipline !== 'sanskrit' && SUBJECT_IDS.includes(activeDiscipline)) {
      setSubject(activeDiscipline);
    }
  }, [activeDiscipline]);

  // Reset unit selection when switching subject
  useEffect(() => {
    setSelectedGuideIdx(0);
    setActiveSheetIdx(0);
    setUnitQuestions([]);
    setQSearch('');
    setQSection('all');
    setQDifficulty('all');
    setQType('all');
    setQPage(1);
    setPicked({});
    setRevealed(new Set());
    const m = manifests[subject];
    if (m?.units?.length) {
      setSelectedUnitFile((prev) => (m.units.some((u) => u.file === prev) ? prev : m.units[0].file));
    }
  }, [subject, manifests]);

  // Lazy-load Study Guides
  useEffect(() => {
    if (subTab !== 'guides') return;
    let cancelled = false;
    setLoadingGuides(true);
    loadSubjectStudyGuides(subject)
      .then((list) => {
        if (!cancelled) setGuides(list);
      })
      .catch((e) => {
        if (!cancelled) toast(e instanceof Error ? e.message : 'Failed to load study guides');
      })
      .finally(() => {
        if (!cancelled) setLoadingGuides(false);
      });
    return () => { cancelled = true; };
  }, [subTab, subject, toast]);

  // Lazy-load A4 Cheat Sheets
  useEffect(() => {
    if (subTab !== 'cheatsheets') return;
    let cancelled = false;
    setLoadingSheets(true);
    loadSubjectCheatsheets(subject)
      .then((list) => {
        if (!cancelled) setCheatsheets(list);
      })
      .catch((e) => {
        if (!cancelled) toast(e instanceof Error ? e.message : 'Failed to load cheat sheets');
      })
      .finally(() => {
        if (!cancelled) setLoadingSheets(false);
      });
    return () => { cancelled = true; };
  }, [subTab, subject, toast]);

  // Lazy-load active Unit Questions
  const loadUnitShard = useCallback(async (subj: SubjectId, unitFile: string) => {
    if (!unitFile) return;
    setLoadingUnit(true);
    try {
      const qs = await loadSubjectUnit(subj, unitFile);
      setUnitQuestions(qs);
      setQPage(1);
      await refreshQuotaAndCaches();
      const unitMeta = manifests[subj]?.units.find((u) => u.file === unitFile);
      const docs: SearchDoc[] = qs.slice(0, 600).map((q) => ({
        id: q.id,
        kind: 'question',
        title: q.stem.replace(/\$+/g, '').slice(0, 72),
        subtitle: `${SUBJECT_META[subj].labelEn} · ${unitMeta?.code ?? q.unit ?? ''} · ${q.exam_section ?? ''}`,
        route: 'subjects',
        refId: `${subj}:${unitFile}`,
        normText: `${q.subtopic ?? ''} ${q.mnemonic ?? ''}`,
      }));
      appendSearchDocs(docs);
    } catch (e) {
      toast(e instanceof Error ? e.message : 'Failed to load unit pack');
    } finally {
      setLoadingUnit(false);
    }
  }, [manifests, appendSearchDocs, refreshQuotaAndCaches, toast]);

  useEffect(() => {
    if (subTab === 'practice' && selectedUnitFile) {
      loadUnitShard(subject, selectedUnitFile);
    }
  }, [subTab, subject, selectedUnitFile, loadUnitShard]);

  const handleDownloadFullPack = async (subj: SubjectId) => {
    if (progress?.active) return;
    const result = await downloadFullSubjectPack(subj, (p) => setProgress({ ...p }));
    await refreshQuotaAndCaches();
    // Index mnemonics + guides + cached questions incrementally into Web Worker
    try {
      const [mnems, gs, cachedQs] = await Promise.all([
        loadSubjectMnemonics(subj),
        loadSubjectStudyGuides(subj),
        loadAllCachedQuestionsForSubject(subj),
      ]);
      const docs: SearchDoc[] = [
        ...mnems.map((m) => ({
          id: `mn-${m.id}`,
          kind: 'mnemonic' as const,
          title: m.title,
          subtitle: `${SUBJECT_META[subj].labelEn} · ${m.unit}`,
          route: 'mnemonics',
          refId: m.id,
          normText: `${m.hook} ${m.expansion} ${m.exam_tip}`,
        })),
        ...gs.map((g) => ({
          id: `sg-${g.id}`,
          kind: 'subject-guide' as const,
          title: g.title_en,
          subtitle: `${SUBJECT_META[subj].labelEn} · ${g.unit_code} Study Guide`,
          route: 'subjects',
          refId: `${subj}:guide:${g.unit_number}`,
          normText: g.summary,
        })),
        ...cachedQs.map((q) => ({
          id: q.id,
          kind: 'question' as const,
          title: q.stem.replace(/\$+/g, '').slice(0, 72),
          subtitle: `${SUBJECT_META[subj].labelEn} · ${q.unit ?? ''}`,
          route: 'subjects',
          refId: `${subj}:unit-${String(q.unit?.match(/\d+/)?.[0] ?? '01').padStart(2, '0')}.json`,
          normText: `${q.subtopic ?? ''} ${q.mnemonic ?? ''}`,
        })),
      ];
      appendSearchDocs(docs);
      toast(
        result.failed.length
          ? `${SUBJECT_META[subj].labelEn}: ${result.failed.length} pack(s) failed`
          : `${SUBJECT_META[subj].labelEn} offline ready (${cachedQs.length.toLocaleString('en-IN')} Qs indexed)`,
      );
    } catch {
      toast(`${SUBJECT_META[subj].labelEn} offline pack saved`);
    }
  };

  const handleRemoveFullPack = async (subj: SubjectId) => {
    await removeFullSubjectPack(subj);
    await refreshQuotaAndCaches();
    if (subj === subject) {
      setUnitQuestions([]);
      setGuides([]);
      setCheatsheets([]);
    }
    toast(`Removed offline cache for ${SUBJECT_META[subj].labelEn}`);
  };

  const handleToggleUnit = async (subj: SubjectId, unit: SubjectUnitMeta) => {
    setBusyUnit(`${subj}:${unit.file}`);
    try {
      const isCached = cachedBySubject[subj].has(unit.file);
      if (isCached) {
        await removeCachedSubjectUnit(subj, unit.file);
        toast(`Removed ${unit.code} cache`);
      } else {
        await loadSubjectUnit(subj, unit.file);
        toast(`Cached ${unit.code} (${unit.question_count} Qs)`);
      }
      await refreshQuotaAndCaches();
    } catch (e) {
      toast(e instanceof Error ? e.message : 'Unit cache update failed');
    } finally {
      setBusyUnit(null);
    }
  };

  const handleIndexAllCached = async () => {
    let totalDocs = 0;
    for (const s of SUBJECT_IDS) {
      const cached = await loadAllCachedQuestionsForSubject(s);
      if (!cached.length) continue;
      const docs: SearchDoc[] = cached.map((q) => ({
        id: q.id,
        kind: 'question',
        title: q.stem.replace(/\$+/g, '').slice(0, 72),
        subtitle: `${SUBJECT_META[s].labelEn} · ${q.unit ?? ''}`,
        route: 'subjects',
        refId: `${s}:unit-01.json`,
        normText: `${q.subtopic ?? ''} ${q.mnemonic ?? ''}`,
      }));
      appendSearchDocs(docs);
      totalDocs += docs.length;
    }
    toast(totalDocs ? `Indexed ${totalDocs.toLocaleString('en-IN')} offline questions in Search Worker` : 'Download a subject pack first to index offline');
  };

  const handleLaunchUnitDrill = async (subj: SubjectId, unit: SubjectUnitMeta) => {
    try {
      const qs = await loadSubjectUnit(subj, unit.file);
      const shuffled = [...qs].sort(() => Math.random() - 0.5).slice(0, 25);
      const neg = subj === 'computer-science' ? 0 : 0.25;
      launchExam(`${SUBJECT_META[subj].labelEn} · ${unit.code} Drill (25 Qs)`, shuffled, neg, {
        preset: `unit-${subj}-${unit.number}`,
        durationSec: 30 * 60,
      });
    } catch (e) {
      toast(e instanceof Error ? e.message : 'Unable to start unit drill');
    }
  };

  const filteredQuestions = useMemo(() => {
    const qLower = qSearch.trim().toLowerCase();
    return unitQuestions.filter((q) => {
      if (qSection !== 'all' && q.exam_section !== qSection) return false;
      if (qDifficulty !== 'all' && String(q.difficulty) !== qDifficulty) return false;
      if (qType !== 'all' && q.type !== qType) return false;
      if (qLower) {
        const hay = `${q.stem} ${q.subtopic ?? ''} ${q.mnemonic ?? ''} ${q.explanation} ${q.formula_or_key_fact ?? ''}`.toLowerCase();
        if (!hay.includes(qLower)) return false;
      }
      return true;
    });
  }, [unitQuestions, qSearch, qSection, qDifficulty, qType]);

  const totalPages = Math.max(1, Math.ceil(filteredQuestions.length / PAGE_SIZE));
  const pagedQuestions = useMemo(
    () => filteredQuestions.slice((qPage - 1) * PAGE_SIZE, qPage * PAGE_SIZE),
    [filteredQuestions, qPage],
  );

  const labelFor = (s: SubjectId) =>
    prefs.lang === 'hi' ? SUBJECT_META[s].labelHi : prefs.lang === 'sa' ? SUBJECT_META[s].labelSa : SUBJECT_META[s].labelEn;

  const activeGuide = guides[selectedGuideIdx] ?? guides[0] ?? null;
  const activeSheet = cheatsheets[activeSheetIdx] ?? cheatsheets[0] ?? null;

  return (
    <div className="stack">
      {/* Header Banner */}
      <section className="hero-banner stack no-print">
        <div className="row-between">
          <div>
            <h2 className="brand-compound" style={{ display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
              <Icon name="subjects" size={24} style={prefs.iconStyle} />
              <span>CSIR-UGC NET Science &amp; CS Hub · 15,000 Verified Q&amp;As</span>
            </h2>
            <p className="ink-2" style={{ fontSize: '0.92rem' }}>
              Unit-sharded offline packs for Physics (5,000 Qs), Botany (5,000 Qs) &amp; Computer Science (5,000 Qs) with local KaTeX equations, study guides, 463+ mnemonics, and A4 print cheat sheets.
            </p>
          </div>
          <div className="row">
            <button type="button" className="btn btn-sm" onClick={() => navigate('mnemonics')}>
              <Icon name="mnemonic" size={16} style={prefs.iconStyle} />
              Mnemonic Vault
            </button>
            <button
              type="button"
              className="btn btn-sm btn-primary"
              onClick={() => {
                setDiscipline(subject);
                navigate('exam');
              }}
            >
              <Icon name="exam" size={16} style={prefs.iconStyle} />
              Launch CBT Mock
            </button>
          </div>
        </div>

        {/* Subject Tabs */}
        <div className="row" role="tablist" aria-label="Science and Computer Science subjects">
          {SUBJECT_IDS.map((s) => {
            const m = manifests[s];
            const cachedCount = cachedBySubject[s].size;
            const totalUnits = m?.units.length ?? 0;
            const active = subject === s;
            return (
              <button
                key={s}
                type="button"
                role="tab"
                aria-selected={active}
                className={`btn ${active ? 'btn-primary' : ''}`}
                onClick={() => {
                  setSubject(s);
                  setDiscipline(s);
                }}
              >
                <Icon name={SUBJECT_META[s].icon} size={18} style={prefs.iconStyle} />
                <span>{labelFor(s)}</span>
                <span className="mono" style={{ fontSize: '0.74rem', opacity: 0.9 }}>
                  {totalUnits ? `${cachedCount}/${totalUnits}` : '…'}
                </span>
              </button>
            );
          })}
        </div>

        {/* Sub-Tabs */}
        <div className="row">
          {([
            ['packs', 'Offline Packs & Units', 'download'],
            ['guides', 'Study Guides', 'book'],
            ['practice', 'Practice Unit Qs', 'drills'],
            ['cheatsheets', 'A4 Cheat Sheets', 'print'],
          ] as const).map(([key, label, icon]) => (
            <button
              key={key}
              type="button"
              className={`chip ${subTab === key ? 'active' : ''}`}
              onClick={() => setSubTab(key)}
            >
              <Icon name={icon} size={14} style={prefs.iconStyle} />
              {label}
            </button>
          ))}
        </div>
      </section>

      {error && (
        <div className="card" style={{ borderColor: 'var(--err)' }}>
          <strong>Failed to load subject manifests</strong>
          <p className="muted">{error}</p>
        </div>
      )}

      {/* Download Progress Bar */}
      {progress && progress.active && (
        <div className="card stack-sm no-print">
          <div className="row-between">
            <strong>Downloading {SUBJECT_META[progress.subject].labelEn} offline pack…</strong>
            <span className="mono" style={{ fontSize: '0.82rem' }}>
              {progress.done} / {progress.total} ({formatMB(progress.bytesDone)} / {formatMB(progress.totalBytes)})
            </span>
          </div>
          <div className="srk-progress-track" role="progressbar" aria-valuenow={progress.done} aria-valuemin={0} aria-valuemax={progress.total}>
            <div
              className="srk-progress-fill"
              style={{ width: `${Math.round((progress.done / Math.max(1, progress.total)) * 100)}%` }}
            />
          </div>
          <div className="muted" style={{ fontSize: '0.8rem' }}>{progress.currentLabel}</div>
        </div>
      )}

      {/* TAB 1: Offline Pack Manager & Unit Overview */}
      {subTab === 'packs' && (
        <div className="stack">
          {/* 3-Subject Offline Pack Summary Strip */}
          <div className="grid-3">
            {SUBJECT_IDS.map((s) => {
              const m = manifests[s];
              const cachedUnits = cachedBySubject[s].size;
              const totalUnits = m?.units.length ?? 0;
              const isFull = totalUnits > 0 && cachedUnits === totalUnits;
              const totalPackBytes = m
                ? m.total_bytes + (m.study_guides_bytes ?? 0) + (m.mnemonics_bytes ?? 0) + (m.cheatsheets_bytes ?? 0)
                : 0;
              return (
                <div key={s} className="card stack-sm" style={s === subject ? { borderColor: 'var(--accent)' } : undefined}>
                  <div className="row-between">
                    <div className="row" style={{ gap: '0.45rem' }}>
                      <Icon name={SUBJECT_META[s].icon} size={20} style={prefs.iconStyle} />
                      <strong>{labelFor(s)}</strong>
                    </div>
                    <span className={`chip ${isFull ? 'chip-secondary' : 'chip-soft'}`}>
                      {isFull ? 'Offline Ready' : `${cachedUnits}/${totalUnits} units`}
                    </span>
                  </div>
                  <div className="muted" style={{ fontSize: '0.8rem' }}>{SUBJECT_META[s].examTag}</div>
                  <div className="row-between" style={{ fontSize: '0.82rem' }}>
                    <span><strong>{m ? m.total_questions.toLocaleString('en-IN') : '5,000'}</strong> Qs · {m?.mnemonics_count ?? 150}+ Mnemonics</span>
                    <span className="mono">{m ? formatMB(totalPackBytes) : '—'}</span>
                  </div>
                  <div className="row" style={{ marginTop: '0.2rem' }}>
                    <button
                      type="button"
                      className="btn btn-sm btn-primary"
                      disabled={Boolean(progress?.active) || !m}
                      onClick={() => handleDownloadFullPack(s)}
                    >
                      <Icon name="download" size={14} style={prefs.iconStyle} />
                      {isFull ? 'Re-verify Pack' : 'Download Offline'}
                    </button>
                    {cachedUnits > 0 && (
                      <button type="button" className="btn btn-sm" onClick={() => handleRemoveFullPack(s)}>
                        Remove
                      </button>
                    )}
                  </div>
                </div>
              );
            })}
          </div>

          {/* Storage Quota & Search Worker Indexer */}
          <div className="card row-between">
            <div className="stack-sm">
              <strong>Offline IndexedDB Storage (`SRK_Pratispardha_Subjects_DB`)</strong>
              <span className="muted" style={{ fontSize: '0.84rem' }}>
                {quota.quota > 0
                  ? `Browser storage used: ${formatMB(quota.usage)} / ${formatMB(quota.quota)} (${((quota.usage / quota.quota) * 100).toFixed(2)}%)`
                  : 'Browser storage estimate unavailable in this environment.'}
              </span>
            </div>
            <button type="button" className="btn btn-sm" onClick={handleIndexAllCached}>
              <Icon name="search" size={14} style={prefs.iconStyle} />
              Index Cached into Quick Jump
            </button>
          </div>

          {/* Unit Shards Grid for Active Subject */}
          {loadingManifest && !activeManifest ? (
            <div className="card muted">Loading {labelFor(subject)} manifest…</div>
          ) : activeManifest ? (
            <div className="card stack">
              <div className="row-between">
                <div>
                  <h3>{activeManifest.title_en} — {activeManifest.units.length} Syllabus Units</h3>
                  <p className="muted" style={{ fontSize: '0.84rem' }}>
                    {activeManifest.title_hi} · {activeManifest.total_questions.toLocaleString('en-IN')} Qs · {activeManifest.study_guides_count} Guides · {activeManifest.mnemonics_count} Mnemonics · {activeManifest.cheatsheets_count} A4 Cheat Sheets
                  </p>
                </div>
                <span className="chip chip-soft mono">{formatMB(activeManifest.total_bytes)} Q-banks</span>
              </div>

              <div className="grid-2">
                {activeManifest.units.map((u) => {
                  const isCached = cachedBySubject[subject].has(u.file);
                  const isBusy = busyUnit === `${subject}:${u.file}`;
                  return (
                    <div key={u.file} className="card-soft stack-sm">
                      <div className="row-between">
                        <span className="chip chip-secondary">{u.code}</span>
                        <div className="row">
                          <span className="mono muted" style={{ fontSize: '0.76rem' }}>{u.question_count} Qs · {formatMB(u.bytes)}</span>
                          {isCached && <span className="pyq-offline-pill">Cached</span>}
                        </div>
                      </div>
                      <strong style={{ fontSize: '0.96rem' }}>{u.title_en}</strong>
                      <div className="muted" style={{ fontSize: '0.82rem' }}>{u.title_hi}</div>
                      <div className="muted" style={{ fontSize: '0.78rem' }}>
                        {u.subtopics.slice(0, 6).join(' · ')}
                        {u.subtopics.length > 6 ? ' …' : ''}
                      </div>
                      <div className="row" style={{ marginTop: '0.2rem' }}>
                        <button
                          type="button"
                          className="btn btn-sm btn-primary"
                          onClick={() => {
                            setSelectedUnitFile(u.file);
                            setSubTab('practice');
                          }}
                        >
                          Practice Unit
                        </button>
                        <button
                          type="button"
                          className="btn btn-sm"
                          onClick={() => handleLaunchUnitDrill(subject, u)}
                        >
                          25-Q Drill
                        </button>
                        <button
                          type="button"
                          className="btn btn-sm"
                          disabled={isBusy}
                          onClick={() => handleToggleUnit(subject, u)}
                        >
                          {isBusy ? 'Working…' : isCached ? 'Clear Cache' : 'Cache Unit'}
                        </button>
                      </div>
                    </div>
                  );
                })}
              </div>
            </div>
          ) : null}
        </div>
      )}

      {/* TAB 2: Study Guides */}
      {subTab === 'guides' && (
        <div className="stack">
          <div className="card row" style={{ gap: '0.45rem' }}>
            {guides.map((g, idx) => (
              <button
                key={g.id}
                type="button"
                className={`chip ${selectedGuideIdx === idx ? 'active' : ''}`}
                onClick={() => setSelectedGuideIdx(idx)}
              >
                {g.unit_code}
              </button>
            ))}
          </div>
          {loadingGuides ? (
            <div className="card muted">Loading {labelFor(subject)} study guides…</div>
          ) : activeGuide ? (
            <article className="card stack">
              <div className="row-between">
                <div>
                  <span className="chip chip-secondary">{activeGuide.unit_code}</span>
                  <h3 style={{ marginTop: '0.35rem' }}>{activeGuide.title_en}</h3>
                  <div className="muted">{activeGuide.title_hi}</div>
                </div>
                <div className="row no-print">
                  <button
                    type="button"
                    className="btn btn-sm"
                    onClick={() => {
                      const front = `${activeGuide.unit_code}: ${activeGuide.title_en} — Core Formulae`;
                      const back = activeGuide.core_formulas.map((f) => `${f.label}: ${f.expr}`).join('\n');
                      addSRSCard('mnemonics', front, back, activeGuide.reference_books[0] ?? activeGuide.title_en, `guide-${activeGuide.id}`);
                    }}
                  >
                    Save Formulas to SRS
                  </button>
                  <button type="button" className="btn btn-sm" onClick={() => window.print()}>
                    <Icon name="print" size={14} style={prefs.iconStyle} />
                    Print
                  </button>
                </div>
              </div>

              <div className="card-soft">
                <MathText as="p" text={activeGuide.summary} />
              </div>

              {activeGuide.key_concepts.length > 0 && (
                <div className="stack-sm">
                  <h4>Key Concepts</h4>
                  <div className="grid-2">
                    {activeGuide.key_concepts.map((kc, i) => (
                      <div key={i} className="card-soft stack-sm">
                        <strong>{kc.heading}</strong>
                        <MathText as="p" text={kc.content} className="ink-2" style={{ fontSize: '0.9rem' }} />
                      </div>
                    ))}
                  </div>
                </div>
              )}

              {activeGuide.core_formulas.length > 0 && (
                <div className="stack-sm">
                  <h4>Core Formulas &amp; Laws</h4>
                  <div className="table-scroll">
                    <table className="data-table">
                      <thead>
                        <tr><th>Concept</th><th>Expression</th><th>Exam Note</th></tr>
                      </thead>
                      <tbody>
                        {activeGuide.core_formulas.map((f, i) => (
                          <tr key={i}>
                            <td><strong>{f.label}</strong></td>
                            <td><MathText text={f.expr} /></td>
                            <td><MathText text={f.note} /></td>
                          </tr>
                        ))}
                      </tbody>
                    </table>
                  </div>
                </div>
              )}

              {activeGuide.high_yield_pitfalls.length > 0 && (
                <div className="pyq-callout pyq-callout-other">
                  <div className="pyq-callout-title">High-Yield Exam Pitfalls</div>
                  <ul style={{ margin: '0.35rem 0 0', paddingLeft: '1.2rem' }}>
                    {activeGuide.high_yield_pitfalls.map((pit, i) => (
                      <li key={i}><MathText text={pit} /></li>
                    ))}
                  </ul>
                </div>
              )}

              {activeGuide.reference_books.length > 0 && (
                <div className="muted" style={{ fontSize: '0.82rem' }}>
                  <strong>Standard References:</strong> {activeGuide.reference_books.join(' · ')}
                </div>
              )}
            </article>
          ) : (
            <div className="card muted">No study guides available yet.</div>
          )}
        </div>
      )}

      {/* TAB 3: Practice Unit Questions */}
      {subTab === 'practice' && (
        <div className="stack">
          <div className="card stack-sm">
            <div className="grid-4">
              <label className="stack-sm">
                <span className="muted" style={{ fontSize: '0.78rem' }}>Unit Shard</span>
                <select
                  className="select"
                  value={selectedUnitFile}
                  onChange={(e) => setSelectedUnitFile(e.target.value)}
                >
                  {(activeManifest?.units ?? []).map((u) => (
                    <option key={u.file} value={u.file}>
                      {u.code}: {u.title_en} ({u.question_count})
                    </option>
                  ))}
                </select>
              </label>
              <label className="stack-sm">
                <span className="muted" style={{ fontSize: '0.78rem' }}>Section</span>
                <select className="select" value={qSection} onChange={(e) => { setQSection(e.target.value); setQPage(1); }}>
                  <option value="all">All Sections</option>
                  <option value="Part B">Part B</option>
                  <option value="Part C">Part C</option>
                  <option value="Paper 2">Paper 2</option>
                </select>
              </label>
              <label className="stack-sm">
                <span className="muted" style={{ fontSize: '0.78rem' }}>Difficulty</span>
                <select className="select" value={qDifficulty} onChange={(e) => { setQDifficulty(e.target.value); setQPage(1); }}>
                  <option value="all">All Levels</option>
                  <option value="1">1 · Foundation</option>
                  <option value="2">2 · NET Part B / Paper 2</option>
                  <option value="3">3 · JRF / Part C</option>
                  <option value="4">4 · Research Analytical</option>
                </select>
              </label>
              <label className="stack-sm">
                <span className="muted" style={{ fontSize: '0.78rem' }}>Question Type</span>
                <select className="select" value={qType} onChange={(e) => { setQType(e.target.value); setQPage(1); }}>
                  <option value="all">All Types</option>
                  <option value="mcq">MCQ</option>
                  <option value="numerical_mcq">Numerical MCQ</option>
                  <option value="assertion_reason">Assertion-Reason</option>
                  <option value="match_list">Match List</option>
                  <option value="statements_ae">Statements A–E</option>
                  <option value="multi_concept">Multi-Concept</option>
                </select>
              </label>
            </div>
            <div className="row-between">
              <input
                className="input"
                style={{ flex: 1, minWidth: 220 }}
                value={qSearch}
                onChange={(e) => { setQSearch(e.target.value); setQPage(1); }}
                placeholder="Filter by keyword, formula, subtopic, or mnemonic…"
              />
              <span className="chip chip-soft">{filteredQuestions.length} matching</span>
              {activeManifest && selectedUnitFile && (
                <button
                  type="button"
                  className="btn btn-sm btn-primary"
                  onClick={() => {
                    const unitMeta = activeManifest.units.find((u) => u.file === selectedUnitFile);
                    if (unitMeta) handleLaunchUnitDrill(subject, unitMeta);
                  }}
                >
                  Launch 25-Q Unit CBT
                </button>
              )}
            </div>
          </div>

          {loadingUnit ? (
            <div className="card muted">Loading unit questions into IndexedDB cache…</div>
          ) : (
            <div className="stack">
              {pagedQuestions.map((q, idx) => {
                const chosen = picked[q.id];
                const isRevealed = revealed.has(q.id) || chosen !== undefined;
                const qNum = (qPage - 1) * PAGE_SIZE + idx + 1;
                return (
                  <article key={q.id} className="card stack-sm pyq-q-card">
                    <div className="row-between">
                      <div className="row" style={{ gap: '0.4rem' }}>
                        <span className="pyq-q-badge">Q{qNum}</span>
                        {q.exam_section && <span className="chip chip-secondary">{q.exam_section}</span>}
                        <span className="chip chip-soft">{q.type}</span>
                        <span className="muted" style={{ fontSize: '0.76rem' }}>L{q.difficulty} · {q.subtopic}</span>
                      </div>
                      <div className="row">
                        <button
                          type="button"
                          className="btn btn-sm"
                          onClick={() => {
                            const front = q.stem;
                            const back = `${q.options[q.correct_index]}\n\n${q.mnemonic ?? ''}\n${q.formula_or_key_fact ?? ''}`.trim();
                            addSRSCard('mnemonics', front, back, `${q.citation.work_title} ${q.citation.locus}`, `q-${q.id}`);
                          }}
                        >
                          + SM-2
                        </button>
                        <button
                          type="button"
                          className="btn btn-sm"
                          onClick={() => setRevealed((prev) => {
                            const next = new Set(prev);
                            if (next.has(q.id)) next.delete(q.id);
                            else next.add(q.id);
                            return next;
                          })}
                        >
                          {isRevealed ? 'Hide' : 'Reveal'}
                        </button>
                      </div>
                    </div>

                    <MathText as="div" text={q.stem} className="pyq-stem" />

                    {q.list_a && q.list_b && (
                      <div className="table-scroll">
                        <table className="data-table">
                          <thead><tr><th>List I</th><th>List II</th></tr></thead>
                          <tbody>
                            {q.list_a.map((a, li) => (
                              <tr key={li}>
                                <td><MathText text={a} /></td>
                                <td><MathText text={q.list_b?.[li] ?? ''} /></td>
                              </tr>
                            ))}
                          </tbody>
                        </table>
                      </div>
                    )}

                    {q.statements && (
                      <div className="card-soft stack-sm">
                        {q.statements.map((st, si) => <MathText key={si} as="div" text={st} />)}
                      </div>
                    )}

                    <div className="grid-2">
                      {q.options.map((opt, oi) => {
                        const isChosen = chosen === oi;
                        const isCorrect = oi === q.correct_index;
                        let cls = 'pyq-opt';
                        if (isRevealed && isCorrect) cls += ' is-correct';
                        else if (isChosen && !isCorrect) cls += ' is-wrong';
                        return (
                          <button
                            key={oi}
                            type="button"
                            className={cls}
                            onClick={() => setPicked((prev) => ({ ...prev, [q.id]: oi }))}
                          >
                            <span className="pyq-opt-label">{['A', 'B', 'C', 'D'][oi]}</span>
                            <MathText text={opt} className="pyq-opt-text" />
                          </button>
                        );
                      })}
                    </div>

                    {isRevealed && (
                      <div className="pyq-analysis-stack">
                        <div className="pyq-answer-line">
                          <strong>Answer ({['A', 'B', 'C', 'D'][q.correct_index]}): </strong>
                          <MathText text={q.options[q.correct_index]} />
                        </div>
                        <div className="pyq-callout pyq-callout-exp">
                          <div className="pyq-callout-title">Derivation &amp; Proof</div>
                          <MathText as="p" text={q.explanation} />
                        </div>
                        {q.formula_or_key_fact && (
                          <div className="card-soft">
                            <strong>Formula / Key Fact: </strong>
                            <MathText text={q.formula_or_key_fact} />
                          </div>
                        )}
                        {q.mnemonic && (
                          <div className="pyq-callout pyq-callout-mnem">
                            <div className="pyq-callout-title">Memory Hook / Mnemonic</div>
                            <MathText as="p" text={q.mnemonic} />
                          </div>
                        )}
                        {q.exam_trap_note && (
                          <div className="pyq-callout pyq-callout-other">
                            <div className="pyq-callout-title">Exam Trap Note</div>
                            <MathText as="p" text={q.exam_trap_note} />
                          </div>
                        )}
                        <div>
                          <button type="button" className="btn btn-sm" onClick={() => openCitation(q.citation)}>
                            Reference: {q.citation.work_title} · {q.citation.locus}
                          </button>
                        </div>
                      </div>
                    )}
                  </article>
                );
              })}

              {filteredQuestions.length === 0 && (
                <div className="card muted">No questions match the current filters.</div>
              )}

              {totalPages > 1 && (
                <div className="card row-between no-print">
                  <button type="button" className="btn btn-sm" disabled={qPage <= 1} onClick={() => setQPage((p) => p - 1)}>
                    Prev Page
                  </button>
                  <span className="muted" style={{ fontSize: '0.84rem' }}>
                    Page {qPage} / {totalPages}
                  </span>
                  <button type="button" className="btn btn-sm" disabled={qPage >= totalPages} onClick={() => setQPage((p) => p + 1)}>
                    Next Page
                  </button>
                </div>
              )}
            </div>
          )}
        </div>
      )}

      {/* TAB 4: Print-Ready A4 Cheat Sheets */}
      {subTab === 'cheatsheets' && (
        <div className="stack">
          <div className="card row-between no-print">
            <div className="row">
              {cheatsheets.map((cs, idx) => (
                <button
                  key={cs.id}
                  type="button"
                  className={`chip ${activeSheetIdx === idx ? 'active' : ''}`}
                  onClick={() => setActiveSheetIdx(idx)}
                >
                  Sheet {cs.number}
                </button>
              ))}
            </div>
            <button type="button" className="btn btn-sm btn-primary" onClick={() => window.print()}>
              <Icon name="print" size={14} style={prefs.iconStyle} />
              Print A4 Cheat Sheet
            </button>
          </div>

          {loadingSheets ? (
            <div className="card muted">Loading A4 cheat sheets…</div>
          ) : activeSheet ? (
            <section className="card stack print-sheet">
              <div>
                <div className="row-between">
                  <span className="chip chip-secondary">
                    Shriradhakrishna Pratispardha · {SUBJECT_META[subject].labelEn} Sheet {activeSheet.number}
                  </span>
                  <span className="muted" style={{ fontSize: '0.78rem' }}>A4 Print-Ready</span>
                </div>
                <h3 style={{ marginTop: '0.45rem' }}>{activeSheet.title_en}</h3>
                <div className="muted" style={{ fontSize: '0.88rem' }}>{activeSheet.title_hi} — {activeSheet.subtitle}</div>
              </div>
              {activeSheet.sections.map((sec, si) => (
                <div key={si} className="stack-sm">
                  <h4 style={{ borderBottom: '1px solid var(--border)', paddingBottom: '0.2rem' }}>{sec.heading}</h4>
                  <div className="table-scroll">
                    <table className="data-table">
                      <tbody>
                        {sec.rows.map((r, ri) => (
                          <tr key={ri}>
                            <td style={{ width: '28%', fontWeight: 700 }}><MathText text={r[0]} /></td>
                            <td style={{ width: '38%' }}><MathText text={r[1]} /></td>
                            <td style={{ width: '34%' }}><MathText text={r[2]} /></td>
                          </tr>
                        ))}
                      </tbody>
                    </table>
                  </div>
                </div>
              ))}
              <div className="muted" style={{ fontSize: '0.74rem', textAlign: 'right' }}>
                Shriradhakrishnasharnam Informatics · GNU AGPL-3.0-or-later
              </div>
            </section>
          ) : (
            <div className="card muted">No cheat sheets available.</div>
          )}
        </div>
      )}
    </div>
  );
};
