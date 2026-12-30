/*
 * Shriradhakrishnasharnam Informatics — Shriradhakrishna Software Ecosystem
 * Copyright (C) 2026 Shriradhakrishnasharnam Informatics
 * Founder: B. R. Shriradhakrishnasharnam
 * SPDX-License-Identifier: AGPL-3.0-or-later
 */

import React, { useEffect, useMemo, useState } from 'react';
import { useApp } from '../app/AppContext';
import type { DisciplineId, Lang, SubjectId, SubjectMnemonic } from '../types/models';
import {
  loadSubjectManifest,
  loadSubjectMnemonics,
  loadSubjectUnit,
  SUBJECT_IDS,
} from '../services/subjectLoader';
import { t } from '../i18n';
import { formatUnitCode, localizeMnemonic } from '../utils/i18nContent';
import { Icon } from '../components/Icons';
import { MathText } from '../components/MathText';

function discLabel(d: 'all' | DisciplineId, lang: Lang): string {
  if (d === 'all') return t(lang, 'allDisciplines');
  if (d === 'physics') return t(lang, 'discPhysics');
  if (d === 'botany') return t(lang, 'discBotany');
  if (d === 'computer-science') return t(lang, 'discCS');
  return t(lang, 'discSanskrit');
}

const PAGE_SIZE = 36;

export function filterMnemonics(
  items: SubjectMnemonic[],
  discipline: 'all' | DisciplineId,
  unit: string,
  query: string,
): SubjectMnemonic[] {
  const q = query.trim().toLowerCase();
  return items.filter((m) => {
    if (discipline !== 'all' && m.subject !== discipline) return false;
    if (unit !== 'all' && m.unit !== unit) return false;
    if (q) {
      const hay = `${m.title} ${m.title_hi ?? ''} ${m.title_sa ?? ''} ${m.hook} ${m.hook_hi ?? ''} ${m.hook_sa ?? ''} ${m.expansion} ${m.expansion_hi ?? ''} ${m.expansion_sa ?? ''} ${m.exam_tip} ${m.formula ?? ''} ${m.unit} ${(m.tags ?? []).join(' ')}`.toLowerCase();
      if (!hay.includes(q)) return false;
    }
    return true;
  });
}

export const MnemonicVaultPage: React.FC = () => {
  const { allQuestions, prefs, routeParam, addSRSCard, launchExam, navigate, toast } = useApp();
  const [subjectMnemonics, setSubjectMnemonics] = useState<SubjectMnemonic[]>([]);
  const [loading, setLoading] = useState(true);
  const [discipline, setDiscipline] = useState<'all' | DisciplineId>('all');
  const [unitFilter, setUnitFilter] = useState<string>('all');
  const [query, setQuery] = useState('');
  const [page, setPage] = useState(1);
  const [busyId, setBusyId] = useState<string | null>(null);

  useEffect(() => {
    let cancelled = false;
    setLoading(true);
    Promise.all(SUBJECT_IDS.map((s) => loadSubjectMnemonics(s).catch(() => [] as SubjectMnemonic[])))
      .then((lists) => {
        if (!cancelled) setSubjectMnemonics(lists.flat());
      })
      .finally(() => {
        if (!cancelled) setLoading(false);
      });
    return () => { cancelled = true; };
  }, []);

  useEffect(() => {
    if (routeParam) {
      if (routeParam === 'physics' || routeParam === 'botany' || routeParam === 'computer-science' || routeParam === 'sanskrit') {
        setDiscipline(routeParam);
      } else {
        const hit = subjectMnemonics.find((m) => m.id === routeParam);
        if (hit) {
          setDiscipline(hit.subject);
          setQuery(hit.title);
        }
      }
    }
  }, [routeParam, subjectMnemonics]);

  const sanskritMnemonics = useMemo<SubjectMnemonic[]>(() => {
    return allQuestions
      .filter((q) => q.mnemonic && q.mnemonic.trim().length > 0)
      .slice(0, 200)
      .map((q) => ({
        id: `sa-q-${q.id}`,
        subject: 'sanskrit',
        unit: q.domain,
        title: q.stem.slice(0, 68),
        hook: q.mnemonic ?? '',
        expansion: q.explanation,
        exam_tip: q.exam_trap_note ?? `${q.citation.work_title} ${q.citation.locus}`,
        tags: q.tags,
      }));
  }, [allQuestions]);

  const allItems = useMemo(
    () => [...subjectMnemonics, ...sanskritMnemonics],
    [subjectMnemonics, sanskritMnemonics],
  );

  const unitOptions = useMemo(() => {
    const scope = discipline === 'all' ? allItems : allItems.filter((m) => m.subject === discipline);
    return Array.from(new Set(scope.map((m) => m.unit))).sort();
  }, [allItems, discipline]);

  const filtered = useMemo(
    () => filterMnemonics(allItems, discipline, unitFilter, query),
    [allItems, discipline, unitFilter, query],
  );

  const totalPages = Math.max(1, Math.ceil(filtered.length / PAGE_SIZE));
  const paged = useMemo(
    () => filtered.slice((page - 1) * PAGE_SIZE, page * PAGE_SIZE),
    [filtered, page],
  );

  const practiceRelated = async (m: SubjectMnemonic) => {
    if (m.subject === 'sanskrit') {
      navigate('drills');
      return;
    }
    setBusyId(m.id);
    try {
      const subj = m.subject as SubjectId;
      const manifest = await loadSubjectManifest(subj);
      const numMatch = m.unit.match(/\d+/);
      const unitMeta = manifest.units.find(
        (u) =>
          (numMatch && u.number === Number(numMatch[0])) ||
          u.code.toLowerCase() === m.unit.toLowerCase() ||
          m.unit.toLowerCase().includes(u.title_en.toLowerCase().slice(0, 10)),
      ) ?? manifest.units[0];
      const qs = await loadSubjectUnit(subj, unitMeta.file);
      const keyTokens = m.title.toLowerCase().split(/\W+/).filter((tok) => tok.length >= 4);
      const ranked = [...qs].sort((a, b) => {
        const score = (x: typeof a) => {
          const hay = `${x.stem} ${x.subtopic ?? ''} ${x.mnemonic ?? ''}`.toLowerCase();
          return keyTokens.reduce((sum, tok) => sum + (hay.includes(tok) ? 1 : 0), 0);
        };
        return score(b) - score(a);
      });
      launchExam(`${discLabel(subj, prefs.lang)} · ${formatUnitCode(m.unit, prefs.lang)}`, ranked.slice(0, 20), subj === 'computer-science' ? 0 : 0.25, {
        preset: `mnem-${subj}-${unitMeta.number}`,
        durationSec: 25 * 60,
      });
    } catch (e) {
      toast(e instanceof Error ? e.message : 'Could not load related questions');
    } finally {
      setBusyId(null);
    }
  };

  return (
    <div className="stack">
      <section className="hero-banner stack">
        <div className="row-between">
          <div>
            <h2 className="brand-compound" style={{ display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
              <Icon name="mnemonic" size={24} style={prefs.iconStyle} />
              <span>{t(prefs.lang, 'mnemTitle')}</span>
            </h2>
            <p className="ink-2" style={{ fontSize: '0.92rem' }}>
              {t(prefs.lang, 'mnemDesc')}
            </p>
          </div>
          <button type="button" className="btn btn-sm" onClick={() => navigate('vault', 'srs')}>
            <Icon name="vault" size={15} style={prefs.iconStyle} />
            {t(prefs.lang, 'openSm2Deck')}
          </button>
        </div>

        <div className="row">
          {(['all', 'physics', 'botany', 'computer-science', 'sanskrit'] as const).map((d) => {
            const count = d === 'all' ? allItems.length : allItems.filter((m) => m.subject === d).length;
            return (
              <button
                key={d}
                type="button"
                className={`chip ${discipline === d ? 'active' : ''}`}
                onClick={() => {
                  setDiscipline(d);
                  setUnitFilter('all');
                  setPage(1);
                }}
              >
                {discLabel(d, prefs.lang)} ({count})
              </button>
            );
          })}
        </div>

        <div className="grid-2">
          <input
            className="input"
            value={query}
            onChange={(e) => { setQuery(e.target.value); setPage(1); }}
            placeholder={t(prefs.lang, 'mnemSearchPlaceholder')}
          />
          <select
            className="select"
            value={unitFilter}
            onChange={(e) => { setUnitFilter(e.target.value); setPage(1); }}
            aria-label={t(prefs.lang, 'allUnits')}
          >
            <option value="all">{t(prefs.lang, 'allUnits')} ({unitOptions.length})</option>
            {unitOptions.map((u) => <option key={u} value={u}>{formatUnitCode(u, prefs.lang)}</option>)}
          </select>
        </div>
      </section>

      {loading ? (
        <div className="card muted">{t(prefs.lang, 'working')}</div>
      ) : (
        <>
          <div className="row-between">
            <span className="muted" style={{ fontSize: '0.84rem' }}>
              {t(prefs.lang, 'showingLabel')} {paged.length} {t(prefs.lang, 'ofLabel')} {filtered.length} {t(prefs.lang, 'mnemonicsShort')}
            </span>
            {totalPages > 1 && <span className="muted" style={{ fontSize: '0.84rem' }}>{t(prefs.lang, 'pageLabel')} {page} / {totalPages}</span>}
          </div>

          <div className="grid-2">
            {paged.map((m) => {
              const lm = localizeMnemonic(m, prefs.lang);
              return (
                <article key={m.id} className="card stack-sm srk-mnem-card">
                  <div className="row-between">
                    <div className="row" style={{ gap: '0.35rem' }}>
                      <span className="chip chip-secondary">{discLabel(m.subject, prefs.lang)}</span>
                      <span className="chip chip-soft">{lm.unit}</span>
                    </div>
                  </div>
                  <strong style={{ fontSize: '1.02rem' }}>
                    <MathText text={lm.title} />
                  </strong>
                  <div className="pyq-callout pyq-callout-mnem">
                    <MathText as="div" text={lm.hook} />
                  </div>
                  <MathText as="p" text={lm.expansion} className="ink-2" style={{ fontSize: '0.88rem' }} />
                  {m.formula && (
                    <div className="card-soft" style={{ fontSize: '0.88rem' }}>
                      <MathText text={m.formula} />
                    </div>
                  )}
                  <div className="muted" style={{ fontSize: '0.8rem' }}>
                    <strong>{t(prefs.lang, 'examTipLabel')}:</strong> <MathText text={lm.examTip} />
                  </div>
                  <div className="row" style={{ marginTop: '0.2rem' }}>
                    <button
                      type="button"
                      className="btn btn-sm btn-primary"
                      onClick={() => {
                        const back = `${lm.hook}\n\n${lm.expansion}${m.formula ? `\n${t(prefs.lang, 'formulaKeyFact')}: ${m.formula}` : ''}\n${t(prefs.lang, 'examTipLabel')}: ${lm.examTip}`;
                        addSRSCard('mnemonics', `[${discLabel(m.subject, prefs.lang)}] ${lm.title}`, back, lm.unit, `mnem-${m.id}`);
                      }}
                    >
                      + {t(prefs.lang, 'addToSm2')}
                    </button>
                    <button
                      type="button"
                      className="btn btn-sm"
                      disabled={busyId === m.id}
                      onClick={() => practiceRelated(m)}
                    >
                      {busyId === m.id ? t(prefs.lang, 'working') : t(prefs.lang, 'practiceRelatedQs')}
                    </button>
                  </div>
                </article>
              );
            })}
          </div>

          {filtered.length === 0 && (
            <div className="card muted">{t(prefs.lang, 'noMatchingQs')}</div>
          )}

          {totalPages > 1 && (
            <div className="card row-between">
              <button type="button" className="btn btn-sm" disabled={page <= 1} onClick={() => setPage((p) => p - 1)}>
                {t(prefs.lang, 'prevPage')}
              </button>
              <span className="muted" style={{ fontSize: '0.84rem' }}>{t(prefs.lang, 'pageLabel')} {page} / {totalPages}</span>
              <button type="button" className="btn btn-sm" disabled={page >= totalPages} onClick={() => setPage((p) => p + 1)}>
                {t(prefs.lang, 'nextPage')}
              </button>
            </div>
          )}
        </>
      )}
    </div>
  );
};
