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
import { t } from '../i18n';
import {
  formatExamSection,
  formatQType,
  localizeCheatSheet,
  localizeGuide,
  localizeManifest,
  localizeQuestion,
  localizeUnitMeta,
} from '../utils/i18nContent';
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
      const docs: SearchDoc[] = cached.map((q) => {
        const hi = q.language_variants?.hi;
        const sa = q.language_variants?.sa;
        const locTitle =
          prefs.lang === 'hi'
            ? hi?.stem ?? q.stem
            : prefs.lang === 'sa'
              ? sa?.stem ?? q.stem
              : q.stem;
        return {
          id: q.id,
          kind: 'question',
          title: locTitle.replace(/\$+/g, '').slice(0, 72),
          subtitle: `${SUBJECT_META[s].labelEn} · ${q.unit ?? ''}`,
          route: 'subjects',
          refId: `${s}:unit-01.json`,
          normText: `${q.stem} ${hi?.stem ?? ''} ${sa?.stem ?? ''} ${q.subtopic ?? ''} ${hi?.subtopic ?? ''} ${sa?.subtopic ?? ''} ${q.mnemonic ?? ''} ${hi?.mnemonic ?? ''} ${sa?.mnemonic ?? ''}`,
        };
      });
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
        const hi = q.language_variants?.hi;
        const sa = q.language_variants?.sa;
        const hay = `${q.stem} ${hi?.stem ?? ''} ${sa?.stem ?? ''} ${q.subtopic ?? ''} ${hi?.subtopic ?? ''} ${q.mnemonic ?? ''} ${hi?.mnemonic ?? ''} ${q.explanation} ${hi?.explanation ?? ''} ${q.formula_or_key_fact ?? ''}`.toLowerCase();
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
  const lmActiveManifest = activeManifest ? localizeManifest(activeManifest, prefs.lang) : null;
  const lgActiveGuide = activeGuide ? localizeGuide(activeGuide, prefs.lang) : null;
  const lcsActiveSheet = activeSheet ? localizeCheatSheet(activeSheet, prefs.lang) : null;

  return (
    <div className="stack">
      {/* Header Banner */}
      <section className="hero-banner stack no-print">
        <div className="row-between">
          <div>
            <h2 className="brand-compound" style={{ display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
              <Icon name="subjects" size={24} style={prefs.iconStyle} />
              <span>{t(prefs.lang, 'subjHubTitle')}</span>
            </h2>
            <p className="ink-2" style={{ fontSize: '0.92rem' }}>
              {t(prefs.lang, 'subjHubDesc')}
            </p>
          </div>
          <div className="row">
            <button type="button" className="btn btn-sm" onClick={() => navigate('mnemonics')}>
              <Icon name="mnemonic" size={16} style={prefs.iconStyle} />
              {t(prefs.lang, 'mnemonicsTitle')}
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
              {t(prefs.lang, 'launchCbtMock')}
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
            ['packs', t(prefs.lang, 'tabPacks'), 'download'],
            ['guides', t(prefs.lang, 'tabGuides'), 'book'],
            ['practice', t(prefs.lang, 'tabPractice'), 'drills'],
            ['cheatsheets', t(prefs.lang, 'tabCheatsheets'), 'print'],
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
            <strong>{t(prefs.lang, 'downloadOffline')} · {labelFor(progress.subject)}…</strong>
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
              const lm = m ? localizeManifest(m, prefs.lang) : null;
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
                      {isFull ? t(prefs.lang, 'offlineReadyPill') : `${cachedUnits}/${totalUnits} ${t(prefs.lang, 'unitsLabel')}`}
                    </span>
                  </div>
                  <div className="muted" style={{ fontSize: '0.8rem' }}>{lm?.examName ?? SUBJECT_META[s].examTag}</div>
                  <div className="row-between" style={{ fontSize: '0.82rem' }}>
                    <span><strong>{m ? m.total_questions.toLocaleString('en-IN') : '5,000'}</strong> {t(prefs.lang, 'qsLabel')} · {m?.mnemonics_count ?? 150}+ {t(prefs.lang, 'mnemonicsShort')}</span>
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
                      {isFull ? t(prefs.lang, 'reverifyPack') : t(prefs.lang, 'downloadOffline')}
                    </button>
                    {cachedUnits > 0 && (
                      <button type="button" className="btn btn-sm" onClick={() => handleRemoveFullPack(s)}>
                        {t(prefs.lang, 'removeLabel')}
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
              <strong>{t(prefs.lang, 'idbStorageLabel')}</strong>
              <span className="muted" style={{ fontSize: '0.84rem' }}>
                {quota.quota > 0
                  ? `${formatMB(quota.usage)} / ${formatMB(quota.quota)} (${((quota.usage / quota.quota) * 100).toFixed(2)}%)`
                  : '—'}
              </span>
            </div>
            <button type="button" className="btn btn-sm" onClick={handleIndexAllCached}>
              <Icon name="search" size={14} style={prefs.iconStyle} />
              {t(prefs.lang, 'indexQuickJump')}
            </button>
          </div>

          {/* Unit Shards Grid for Active Subject */}
          {loadingManifest && !activeManifest ? (
            <div className="card muted">{t(prefs.lang, 'working')}</div>
          ) : activeManifest && lmActiveManifest ? (
            <div className="card stack">
              <div className="row-between">
                <div>
                  <h3>{lmActiveManifest.title} — {activeManifest.units.length} {t(prefs.lang, 'syllabusUnitsLabel')}</h3>
                  <p className="muted" style={{ fontSize: '0.84rem' }}>
                    {lmActiveManifest.secondaryTitle ? `${lmActiveManifest.secondaryTitle} · ` : ''}{activeManifest.total_questions.toLocaleString('en-IN')} {t(prefs.lang, 'qsLabel')} · {activeManifest.study_guides_count} {t(prefs.lang, 'guidesShort')} · {activeManifest.mnemonics_count} {t(prefs.lang, 'mnemonicsShort')} · {activeManifest.cheatsheets_count} {t(prefs.lang, 'sheetsShort')}
                  </p>
                </div>
                <span className="chip chip-soft mono">{formatMB(activeManifest.total_bytes)} {t(prefs.lang, 'qBanksLabel')}</span>
              </div>

              <div className="grid-2">
                {activeManifest.units.map((u) => {
                  const lu = localizeUnitMeta(u, prefs.lang);
                  const isCached = cachedBySubject[subject].has(u.file);
                  const isBusy = busyUnit === `${subject}:${u.file}`;
                  return (
                    <div key={u.file} className="card-soft stack-sm">
                      <div className="row-between">
                        <span className="chip chip-secondary">{lu.code}</span>
                        <div className="row">
                          <span className="mono muted" style={{ fontSize: '0.76rem' }}>{u.question_count} {t(prefs.lang, 'qsLabel')} · {formatMB(u.bytes)}</span>
                          {isCached && <span className="pyq-offline-pill">{t(prefs.lang, 'cachedPill')}</span>}
                        </div>
                      </div>
                      <strong style={{ fontSize: '0.96rem' }}>{lu.title}</strong>
                      {lu.secondaryTitle && <div className="muted" style={{ fontSize: '0.82rem' }}>{lu.secondaryTitle}</div>}
                      <div className="muted" style={{ fontSize: '0.78rem' }}>
                        {lu.subtopics.slice(0, 6).join(' · ')}
                        {lu.subtopics.length > 6 ? ' …' : ''}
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
                          {t(prefs.lang, 'practiceUnit')}
                        </button>
                        <button
                          type="button"
                          className="btn btn-sm"
                          onClick={() => handleLaunchUnitDrill(subject, u)}
                        >
                          {t(prefs.lang, 'drill25Q')}
                        </button>
                        <button
                          type="button"
                          className="btn btn-sm"
                          disabled={isBusy}
                          onClick={() => handleToggleUnit(subject, u)}
                        >
                          {isBusy ? t(prefs.lang, 'working') : isCached ? t(prefs.lang, 'clearCache') : t(prefs.lang, 'cacheUnit')}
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
            {guides.map((g, idx) => {
              const lg = localizeGuide(g, prefs.lang);
              return (
                <button
                  key={g.id}
                  type="button"
                  className={`chip ${selectedGuideIdx === idx ? 'active' : ''}`}
                  onClick={() => setSelectedGuideIdx(idx)}
                >
                  {lg.unitCode}
                </button>
              );
            })}
          </div>
          {loadingGuides ? (
            <div className="card muted">{t(prefs.lang, 'working')}</div>
          ) : activeGuide && lgActiveGuide ? (
            <article className="card stack">
              <div className="row-between">
                <div>
                  <span className="chip chip-secondary">{lgActiveGuide.unitCode}</span>
                  <h3 style={{ marginTop: '0.35rem' }}>{lgActiveGuide.title}</h3>
                  {lgActiveGuide.secondaryTitle && <div className="muted">{lgActiveGuide.secondaryTitle}</div>}
                </div>
                <div className="row no-print">
                  <button
                    type="button"
                    className="btn btn-sm"
                    onClick={() => {
                      const front = `${lgActiveGuide.unitCode}: ${lgActiveGuide.title}`;
                      const back = lgActiveGuide.coreFormulas.map((f) => `${f.label}: ${f.expr}`).join('\n');
                      addSRSCard('mnemonics', front, back, activeGuide.reference_books[0] ?? lgActiveGuide.title, `guide-${activeGuide.id}`);
                    }}
                  >
                    {t(prefs.lang, 'saveFormulasSrs')}
                  </button>
                  <button type="button" className="btn btn-sm" onClick={() => window.print()}>
                    <Icon name="print" size={14} style={prefs.iconStyle} />
                    {t(prefs.lang, 'print')}
                  </button>
                </div>
              </div>

              <div className="card-soft">
                <MathText as="p" text={lgActiveGuide.summary} />
              </div>

              {lgActiveGuide.keyConcepts.length > 0 && (
                <div className="stack-sm">
                  <h4>{t(prefs.lang, 'keyConcepts')}</h4>
                  <div className="grid-2">
                    {lgActiveGuide.keyConcepts.map((kc, i) => (
                      <div key={i} className="card-soft stack-sm">
                        <strong>{kc.heading}</strong>
                        <MathText as="p" text={kc.content} className="ink-2" style={{ fontSize: '0.9rem' }} />
                      </div>
                    ))}
                  </div>
                </div>
              )}

              {lgActiveGuide.coreFormulas.length > 0 && (
                <div className="stack-sm">
                  <h4>{t(prefs.lang, 'coreFormulas')}</h4>
                  <div className="table-scroll">
                    <table className="data-table">
                      <thead>
                        <tr>
                          <th>{t(prefs.lang, 'colConcept')}</th>
                          <th>{t(prefs.lang, 'colExpression')}</th>
                          <th>{t(prefs.lang, 'colExamNote')}</th>
                        </tr>
                      </thead>
                      <tbody>
                        {lgActiveGuide.coreFormulas.map((f, i) => (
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

              {lgActiveGuide.highYieldPitfalls.length > 0 && (
                <div className="pyq-callout pyq-callout-other">
                  <div className="pyq-callout-title">{t(prefs.lang, 'highYieldPitfalls')}</div>
                  <ul style={{ margin: '0.35rem 0 0', paddingLeft: '1.2rem' }}>
                    {lgActiveGuide.highYieldPitfalls.map((pit, i) => (
                      <li key={i}><MathText text={pit} /></li>
                    ))}
                  </ul>
                </div>
              )}

              {activeGuide.reference_books.length > 0 && (
                <div className="muted" style={{ fontSize: '0.82rem' }}>
                  <strong>{t(prefs.lang, 'stdReferences')}:</strong> {activeGuide.reference_books.join(' · ')}
                </div>
              )}
            </article>
          ) : (
            <div className="card muted">{t(prefs.lang, 'noGuides')}</div>
          )}
        </div>
      )}

      {/* TAB 3: Practice Unit Questions */}
      {subTab === 'practice' && (
        <div className="stack">
          <div className="card stack-sm">
            <div className="grid-4">
              <label className="stack-sm">
                <span className="muted" style={{ fontSize: '0.78rem' }}>{t(prefs.lang, 'unitShard')}</span>
                <select
                  className="select"
                  value={selectedUnitFile}
                  onChange={(e) => setSelectedUnitFile(e.target.value)}
                >
                  {(activeManifest?.units ?? []).map((u) => {
                    const lu = localizeUnitMeta(u, prefs.lang);
                    return (
                      <option key={u.file} value={u.file}>
                        {lu.code}: {lu.title} ({u.question_count})
                      </option>
                    );
                  })}
                </select>
              </label>
              <label className="stack-sm">
                <span className="muted" style={{ fontSize: '0.78rem' }}>{t(prefs.lang, 'sectionLabel')}</span>
                <select className="select" value={qSection} onChange={(e) => { setQSection(e.target.value); setQPage(1); }}>
                  <option value="all">{t(prefs.lang, 'allSections')}</option>
                  <option value="Part B">{formatExamSection('Part B', prefs.lang)}</option>
                  <option value="Part C">{formatExamSection('Part C', prefs.lang)}</option>
                  <option value="Paper 2">{formatExamSection('Paper 2', prefs.lang)}</option>
                </select>
              </label>
              <label className="stack-sm">
                <span className="muted" style={{ fontSize: '0.78rem' }}>{t(prefs.lang, 'difficultyLabel')}</span>
                <select className="select" value={qDifficulty} onChange={(e) => { setQDifficulty(e.target.value); setQPage(1); }}>
                  <option value="all">{t(prefs.lang, 'allLevels')}</option>
                  <option value="1">1</option>
                  <option value="2">2</option>
                  <option value="3">3</option>
                  <option value="4">4</option>
                </select>
              </label>
              <label className="stack-sm">
                <span className="muted" style={{ fontSize: '0.78rem' }}>{t(prefs.lang, 'qTypeLabel')}</span>
                <select className="select" value={qType} onChange={(e) => { setQType(e.target.value); setQPage(1); }}>
                  <option value="all">{t(prefs.lang, 'allTypes')}</option>
                  <option value="mcq">{formatQType('mcq', prefs.lang)}</option>
                  <option value="numerical_mcq">{formatQType('numerical_mcq', prefs.lang)}</option>
                  <option value="assertion_reason">{formatQType('assertion_reason', prefs.lang)}</option>
                  <option value="match_list">{formatQType('match_list', prefs.lang)}</option>
                  <option value="statements_ae">{formatQType('statements_ae', prefs.lang)}</option>
                  <option value="multi_concept">{formatQType('multi_concept', prefs.lang)}</option>
                </select>
              </label>
            </div>
            <div className="row-between">
              <input
                className="input"
                style={{ flex: 1, minWidth: 220 }}
                value={qSearch}
                onChange={(e) => { setQSearch(e.target.value); setQPage(1); }}
                placeholder={t(prefs.lang, 'filterPlaceholder')}
              />
              <span className="chip chip-soft">{filteredQuestions.length} {t(prefs.lang, 'matchingLabel')}</span>
              {activeManifest && selectedUnitFile && (
                <button
                  type="button"
                  className="btn btn-sm btn-primary"
                  onClick={() => {
                    const unitMeta = activeManifest.units.find((u) => u.file === selectedUnitFile);
                    if (unitMeta) handleLaunchUnitDrill(subject, unitMeta);
                  }}
                >
                  {t(prefs.lang, 'launchUnitCbt')}
                </button>
              )}
            </div>
          </div>

          {loadingUnit ? (
            <div className="card muted">{t(prefs.lang, 'working')}</div>
          ) : (
            <div className="stack">
              {pagedQuestions.map((q, idx) => {
                const lq = localizeQuestion(q, prefs.lang);
                const chosen = picked[q.id];
                const isRevealed = revealed.has(q.id) || chosen !== undefined;
                const qNum = (qPage - 1) * PAGE_SIZE + idx + 1;
                return (
                  <article key={q.id} className="card stack-sm pyq-q-card">
                    <div className="row-between">
                      <div className="row" style={{ gap: '0.4rem' }}>
                        <span className="pyq-q-badge">Q{qNum}</span>
                        {q.exam_section && <span className="chip chip-secondary">{formatExamSection(q.exam_section, prefs.lang)}</span>}
                        <span className="chip chip-soft">{formatQType(q.type, prefs.lang)}</span>
                        <span className="muted" style={{ fontSize: '0.76rem' }}>L{q.difficulty} · {lq.subtopic ?? q.subtopic}</span>
                      </div>
                      <div className="row">
                        <button
                          type="button"
                          className="btn btn-sm"
                          onClick={() => {
                            const front = lq.stem;
                            const back = `${lq.options[q.correct_index]}\n\n${lq.mnemonic ?? ''}\n${lq.formula_or_key_fact ?? ''}`.trim();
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
                          {isRevealed ? t(prefs.lang, 'hideLabel') : t(prefs.lang, 'revealLabel')}
                        </button>
                      </div>
                    </div>

                    <MathText as="div" text={lq.stem} className="pyq-stem" />

                    {lq.list_a && lq.list_b && (
                      <div className="table-scroll">
                        <table className="data-table">
                          <thead><tr><th>{t(prefs.lang, 'listI')}</th><th>{t(prefs.lang, 'listII')}</th></tr></thead>
                          <tbody>
                            {lq.list_a.map((a, li) => (
                              <tr key={li}>
                                <td><MathText text={a} /></td>
                                <td><MathText text={lq.list_b?.[li] ?? ''} /></td>
                              </tr>
                            ))}
                          </tbody>
                        </table>
                      </div>
                    )}

                    {lq.statements && (
                      <div className="card-soft stack-sm">
                        {lq.statements.map((st, si) => <MathText key={si} as="div" text={st} />)}
                      </div>
                    )}

                    <div className="grid-2">
                      {lq.options.map((opt, oi) => {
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
                          <strong>{t(prefs.lang, 'answerLabel')} ({['A', 'B', 'C', 'D'][q.correct_index]}): </strong>
                          <MathText text={lq.options[q.correct_index]} />
                        </div>
                        <div className="pyq-callout pyq-callout-exp">
                          <div className="pyq-callout-title">{t(prefs.lang, 'derivationTitle')}</div>
                          <MathText as="p" text={lq.explanation} />
                        </div>
                        {lq.formula_or_key_fact && (
                          <div className="card-soft">
                            <strong>{t(prefs.lang, 'formulaKeyFact')}: </strong>
                            <MathText text={lq.formula_or_key_fact} />
                          </div>
                        )}
                        {lq.mnemonic && (
                          <div className="pyq-callout pyq-callout-mnem">
                            <div className="pyq-callout-title">{t(prefs.lang, 'memoryHookTitle')}</div>
                            <MathText as="p" text={lq.mnemonic} />
                          </div>
                        )}
                        {lq.exam_trap_note && (
                          <div className="pyq-callout pyq-callout-other">
                            <div className="pyq-callout-title">{t(prefs.lang, 'examTrapTitle')}</div>
                            <MathText as="p" text={lq.exam_trap_note} />
                          </div>
                        )}
                        <div>
                          <button type="button" className="btn btn-sm" onClick={() => openCitation(q.citation)}>
                            {t(prefs.lang, 'referenceLabel')}: {q.citation.work_title} · {q.citation.locus}
                          </button>
                        </div>
                      </div>
                    )}
                  </article>
                );
              })}

              {filteredQuestions.length === 0 && (
                <div className="card muted">{t(prefs.lang, 'noMatchingQs')}</div>
              )}

              {totalPages > 1 && (
                <div className="card row-between no-print">
                  <button type="button" className="btn btn-sm" disabled={qPage <= 1} onClick={() => setQPage((p) => p - 1)}>
                    {t(prefs.lang, 'prevPage')}
                  </button>
                  <span className="muted" style={{ fontSize: '0.84rem' }}>
                    {t(prefs.lang, 'pageLabel')} {qPage} / {totalPages}
                  </span>
                  <button type="button" className="btn btn-sm" disabled={qPage >= totalPages} onClick={() => setQPage((p) => p + 1)}>
                    {t(prefs.lang, 'nextPage')}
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
                  {t(prefs.lang, 'sheetLabel')} {cs.number}
                </button>
              ))}
            </div>
            <button type="button" className="btn btn-sm btn-primary" onClick={() => window.print()}>
              <Icon name="print" size={14} style={prefs.iconStyle} />
              {t(prefs.lang, 'printA4Sheet')}
            </button>
          </div>

          {loadingSheets ? (
            <div className="card muted">{t(prefs.lang, 'working')}</div>
          ) : activeSheet && lcsActiveSheet ? (
            <section className="card stack print-sheet">
              <div>
                <div className="row-between">
                  <span className="chip chip-secondary">
                    {t(prefs.lang, 'appName')} · {labelFor(subject)} {t(prefs.lang, 'sheetLabel')} {activeSheet.number}
                  </span>
                  <span className="muted" style={{ fontSize: '0.78rem' }}>{t(prefs.lang, 'a4PrintReady')}</span>
                </div>
                <h3 style={{ marginTop: '0.45rem' }}>{lcsActiveSheet.title}</h3>
                <div className="muted" style={{ fontSize: '0.88rem' }}>
                  {lcsActiveSheet.secondaryTitle ? `${lcsActiveSheet.secondaryTitle} — ` : ''}{lcsActiveSheet.subtitle}
                </div>
              </div>
              {lcsActiveSheet.sections.map((sec, si) => (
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
                {t(prefs.lang, 'initiativeLine')} · GNU AGPL-3.0-or-later
              </div>
            </section>
          ) : (
            <div className="card muted">{t(prefs.lang, 'noSheets')}</div>
          )}
        </div>
      )}
    </div>
  );
};
