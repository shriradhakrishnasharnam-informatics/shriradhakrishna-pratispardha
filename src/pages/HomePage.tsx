/*
 * Shriradhakrishnasharnam Informatics — Shriradhakrishna Software Ecosystem
 * Copyright (C) 2026 Shriradhakrishnasharnam Informatics
 * Founder: B. R. Shriradhakrishnasharnam
 * SPDX-License-Identifier: AGPL-3.0-or-later
 */

import React, { useMemo, useState } from 'react';
import { useApp } from '../app/AppContext';
import { t, pickLang } from '../i18n';
import { computePanchangam, PANCHANG_CITIES } from '../utils/panchangam';
import { renderScript } from '../utils/sanskrit/transliterate';
import { isCardDue } from '../utils/sm2';
import type { NavRoute } from '../types/models';

const HUB_CARDS: Array<{ route: NavRoute; param?: string; title_sa: string; title_hi: string; title_en: string; desc: string }> = [
  { route: 'subjects', title_sa: 'विज्ञान-सङ्गणक-केन्द्रम् (१५,००० प्रश्नाः)', title_hi: 'CSIR / NET हब (१५,००० प्रश्न)', title_en: 'Physics · Botany · CS (15,000 Qs)', desc: 'Unit-sharded offline packs, local KaTeX equations, study guides, 463+ mnemonics & A4 cheat sheets' },
  { route: 'mnemonics', title_sa: 'स्मृति-सूत्र-कोशः', title_hi: 'स्मृति-सूत्र कोश (463+)', title_en: 'Cross-Subject Mnemonic Vault', desc: 'Searchable acronyms, sign rules, formulas & SM-2 flashcards across Physics, Botany, CS & Sanskrit' },
  { route: 'pyq', title_sa: 'विगतवर्ष-प्रश्नपत्र-महासङ्ग्रहः', title_hi: 'PYQ महासंग्रह (४१ पेपर)', title_en: '41 Solved PYQ Papers · 4,066+ Qs', desc: 'PhD, UPHESC, UPSC, EPFO, UGC NET 73, BPSC, STET, UPPSC, HPSC & RPSC — with Other Options & Mnemonics' },
  { route: 'curriculum', title_sa: 'संस्कृतप्रवेशः', title_hi: 'संस्कृतप्रवेश', title_en: '11-Tier Zero-to-Śāstra Course', desc: 'Interactive Lesson Lab, Locked-Until-Decoded & Workbooks' },
  { route: 'library', param: 'courses', title_sa: 'शास्त्रप्रवेशः', title_hi: 'शास्त्रप्रवेश', title_en: 'Guided Grantha Courses', desc: 'Tarkasaṅgraha, Sāṅkhyakārikā, Vedāntasāra & Kāvyaprakāśa' },
  { route: 'library', param: 'books', title_sa: 'शास्त्रग्रन्थाः', title_hi: 'शास्त्रग्रन्थ', title_en: 'Multi-Tier Śāstra Editions', desc: 'Mūla + Commentary + Pratīka cross-links & citations' },
  { route: 'library', param: 'books', title_sa: 'काव्यग्रन्थाः', title_hi: 'काव्यग्रन्थ', title_en: 'Classical Kāvya Reader', desc: 'Live Chandas meter badges, Anvaya & Chant Audio' },
  { route: 'library', param: 'monographs', title_sa: 'शोध-लेखमाला', title_hi: 'शोध-लेखमाला', title_en: 'Śāstra Research Monographs', desc: 'Footnoted essays across 12 classical domains' },
  { route: 'exam', title_sa: 'प्रतिस्पर्धा एवं अभ्यासः', title_hi: 'प्रतिस्पर्धा व CBT', title_en: 'CBT Exam Arena & Drills', desc: 'CSIR/UGC NET sectioned blueprints + 567+ curated Sanskrit Qs' },
  { route: 'dialogues', title_sa: 'संवाद एवं शोधलेखनम्', title_hi: 'संवाद व शोधलेखन', title_en: '15 Dialogues & 96 Thesis Frames', desc: 'Situational Śāstrārtha turns & doctoral phrasebook' },
  { route: 'tools', title_sa: 'उपकरण-प्रयोगशाला', title_hi: 'उपकरण-प्रयोगशाला', title_en: '108 Dhātus, Labs & Lekhanī Press', desc: '10 Lakāras, Chandas, Sandhi, Aṣṭādhyāyī, Slides' },
];

export const HomePage: React.FC = () => {
  const { data, allQuestions, prefs, updatePrefs, navigate, openCitation, addSRSCard, playAudio, srsCards } = useApp();
  const [gemCat, setGemCat] = useState<'all' | 'subhashita' | 'sutra' | 'nyaya'>('all');
  const [gemIdx, setGemIdx] = useState(0);
  const [dqPick, setDqPick] = useState<number | null>(null);

  const panchang = useMemo(() => computePanchangam(new Date(), prefs.panchangCity), [prefs.panchangCity]);
  const filteredGems = useMemo(() => (gemCat === 'all' ? data.gems : data.gems.filter((g) => g.category === gemCat)), [data.gems, gemCat]);
  const activeGem = filteredGems[gemIdx % Math.max(1, filteredGems.length)];
  const dueCount = useMemo(() => srsCards.filter((c) => isCardDue(c)).length, [srsCards]);
  const todayStr = new Date().toISOString().slice(0, 10);
  const sprintDoneToday = prefs.sprintDaysCompleted.includes(todayStr);

  const dailyQ = useMemo(() => {
    if (!allQuestions.length) return null;
    const dayIdx = Math.floor(Date.now() / 86400000) % allQuestions.length;
    return allQuestions[dayIdx];
  }, [allQuestions]);

  return (
    <div className="stack">
      {/* Hero Sanctuary */}
      <section className="hero-banner stack">
        <div className="row-between">
          <div className="row">
            <span className="greeting-pill">{t(prefs.lang, 'greeting')}</span>
            <span className="chip chip-secondary">{t(prefs.lang, 'motto')}</span>
          </div>
          <span className="chip chip-soft">{t(prefs.lang, 'offlineReady')}</span>
        </div>
        <div>
          <h1 className="brand-compound" style={{ fontSize: 'clamp(1.45rem, 3vw, 2.05rem)' }}>
            {t(prefs.lang, 'appName')}
          </h1>
          <p className="ink-2">{t(prefs.lang, 'appSubtitle')}</p>
        </div>
        <div className="row">
          <button type="button" className="btn btn-primary" onClick={() => navigate('pyq')}>{t(prefs.lang, 'navPyq')} (41 Papers) →</button>
          <button type="button" className="btn" onClick={() => navigate('exam')}>{t(prefs.lang, 'navExam')}</button>
          <button type="button" className="btn" onClick={() => navigate('curriculum')}>{t(prefs.lang, 'navCurriculum')}</button>
          <button type="button" className="btn" onClick={() => navigate('tools', 'dhatu')}>108 Dhātus</button>
        </div>
      </section>

      {/* Today's Pañcāṅgam Strip */}
      <section className="card stack-sm">
        <div className="row-between">
          <strong style={{ fontFamily: 'var(--font-serif)' }}>☀ {t(prefs.lang, 'panchangamStrip')} — विक्रम संवत् {panchang.vikramSamvat} ({panchang.samvatsara})</strong>
          <div className="row">
            <select
              className="select"
              style={{ width: 'auto', minHeight: 34, padding: '0.2rem 0.6rem', fontSize: '0.82rem' }}
              value={prefs.panchangCity}
              onChange={(e) => updatePrefs({ panchangCity: e.target.value })}
              aria-label="Pañcāṅgam city"
            >
              {PANCHANG_CITIES.map((c) => <option key={c.id} value={c.id}>{c.name_hi} ({c.name_en})</option>)}
            </select>
            <button type="button" className="btn btn-sm" onClick={() => navigate('tools', 'panchang')}>Full View</button>
            <a className="btn btn-sm" href="https://shriradhakrishnasharnam-informatics.github.io/shriradhakrishna-panchangam/" target="_blank" rel="noopener noreferrer">
              {t(prefs.lang, 'openPanchangam')} ↗
            </a>
          </div>
        </div>
        <div className="row" style={{ fontSize: '0.86rem' }}>
          <span className="chip chip-soft">{panchang.masa} · {panchang.paksha}</span>
          <span className="chip">{panchang.tithi}</span>
          <span className="chip">{prefs.lang === 'en' ? panchang.vara_en : prefs.lang === 'hi' ? panchang.vara_hi : panchang.vara_sa}</span>
          <span className="chip">नक्षत्र: {panchang.nakshatra}</span>
          <span className="chip">योग: {panchang.yoga}</span>
          <span className="chip">☀ {panchang.sunrise} – {panchang.sunset} IST</span>
        </div>
      </section>

      {/* Resume Strip */}
      <section className="grid-3">
        <div className="card card-interactive" onClick={() => navigate('vault', 'srs')}>
          <div className="muted" style={{ fontSize: '0.8rem' }}>{t(prefs.lang, 'dueCards')}</div>
          <div style={{ fontSize: '1.6rem', fontWeight: 700 }}>{dueCount}</div>
          <div className="muted" style={{ fontSize: '0.78rem' }}>Total SRS: {srsCards.length}</div>
        </div>
        <div className="card card-interactive" onClick={() => navigate('pyq')}>
          <div className="muted" style={{ fontSize: '0.8rem' }}>Curated + PYQ Question Bank</div>
          <div style={{ fontSize: '1.6rem', fontWeight: 700 }}>{(allQuestions.length + 4066).toLocaleString('en-IN')}+</div>
          <div className="muted" style={{ fontSize: '0.78rem' }}>41 PYQ Papers · 3,280 Other-Opt · 1,420 Mnemonics</div>
        </div>
        <div className="card row-between">
          <div>
            <div className="muted" style={{ fontSize: '0.8rem' }}>{t(prefs.lang, 'sprintTitle')}</div>
            <div style={{ fontSize: '1.5rem', fontWeight: 700 }}>{prefs.sprintDaysCompleted.length} / 30</div>
          </div>
          <button
            type="button"
            className={`btn btn-sm ${sprintDoneToday ? '' : 'btn-primary'}`}
            onClick={() => {
              if (!sprintDoneToday) {
                updatePrefs({ sprintDaysCompleted: [...prefs.sprintDaysCompleted, todayStr] });
              }
            }}
          >
            {sprintDoneToday ? t(prefs.lang, 'completedToday') : t(prefs.lang, 'markTodayDone')}
          </button>
        </div>
      </section>

      {/* 8 Sanctuary Hub Cards (2-Column Tablet Grid) */}
      <section className="grid-2">
        {HUB_CARDS.map((card) => (
          <button
            key={card.title_sa}
            type="button"
            className="card card-interactive stack-sm"
            style={{ textAlign: 'left' }}
            onClick={() => navigate(card.route, card.param ?? null)}
          >
            <strong style={{ fontFamily: 'var(--font-serif)', fontSize: '1.14rem', color: 'var(--accent)' }}>
              {pickLang(prefs.lang, { sa: card.title_sa, hi: card.title_hi, en: card.title_en })}
            </strong>
            <span className="muted" style={{ fontSize: '0.84rem' }}>{card.title_en}</span>
            <span className="ink-2" style={{ fontSize: '0.88rem' }}>{card.desc}</span>
          </button>
        ))}
      </section>

      {/* Daily Svādhyāya & Kaṇṭhapāṭha Memorizer */}
      {activeGem && (
        <section className="card stack">
          <div className="row-between">
            <h2 style={{ fontSize: '1.22rem' }}>{t(prefs.lang, 'dailySvadhyaya')}</h2>
            <div className="row">
              {([
                ['all', `All (${data.gems.length})`],
                ['subhashita', 'Subhāṣita / Kārikā'],
                ['sutra', 'Sūtra / Lakṣaṇa'],
                ['nyaya', 'Laukika-Nyāya'],
              ] as const).map(([k, lbl]) => (
                <button key={k} type="button" className={`chip ${gemCat === k ? 'active' : ''}`} onClick={() => { setGemCat(k); setGemIdx(0); }}>
                  {lbl}
                </button>
              ))}
              <button type="button" className="btn btn-sm" onClick={() => setGemIdx((i) => (i - 1 + filteredGems.length) % filteredGems.length)}>‹</button>
              <button type="button" className="btn btn-sm" onClick={() => setGemIdx((i) => (i + 1) % filteredGems.length)}>›</button>
            </div>
          </div>

          <div className="card-soft stack-sm">
            <div className="row-between">
              <span className="chip chip-soft">{activeGem.author} · {activeGem.work} §{activeGem.locus} · {activeGem.topic}</span>
              <button type="button" className="btn btn-sm" onClick={() => playAudio(activeGem.text_sa)}>🔊 Listen</button>
            </div>
            <p className="serif-verse" style={{ fontSize: '1.22rem' }}>
              {renderScript(activeGem.text_sa, prefs.script, prefs.stripVedicAccents)}
            </p>
            <p className="ink-2" style={{ fontSize: '0.9rem' }}>{activeGem.commentary_sa}</p>
            <p style={{ fontSize: '0.94rem' }}>{prefs.lang === 'en' ? activeGem.meaning_en : activeGem.meaning_hi}</p>
            <div className="row" style={{ marginTop: '0.25rem' }}>
              <button type="button" className="btn btn-sm" onClick={() => openCitation({ work_title: activeGem.work, locus: activeGem.locus, author: activeGem.author, excerpt_sa: `${activeGem.anvaya ?? ''}\n${activeGem.sandhi_note ?? ''}`.trim() })}>
                {t(prefs.lang, 'sandhiAnvaya')}
              </button>
              <button type="button" className="btn btn-sm" onClick={() => openCitation({ work_title: activeGem.work, locus: activeGem.locus, author: activeGem.author, excerpt_sa: activeGem.text_sa, tika: activeGem.commentary_sa })}>
                {t(prefs.lang, 'openSource')}
              </button>
              <button type="button" className="btn btn-sm btn-primary" onClick={() => addSRSCard('kanthapatha', activeGem.text_sa, `${activeGem.meaning_hi}\n${activeGem.meaning_en}`, `${activeGem.work} ${activeGem.locus}`, activeGem.id)}>
                {t(prefs.lang, 'addSRS')}
              </button>
            </div>
          </div>
        </section>
      )}

      {/* Daily Competitive Question */}
      {dailyQ && (
        <section className="card stack">
          <div className="row-between">
            <h2 style={{ fontSize: '1.16rem' }}>{t(prefs.lang, 'dailyQuestion')}</h2>
            <span className="chip chip-secondary">{dailyQ.domain} · {dailyQ.type}</span>
          </div>
          <p className="serif-verse">{renderScript(dailyQ.stem, prefs.script, prefs.stripVedicAccents)}</p>
          <div className="grid-2">
            {dailyQ.options.map((opt, idx) => {
              const chosen = dqPick === idx;
              const isCorrect = idx === dailyQ.correct_index;
              const bg = dqPick === null ? undefined : isCorrect ? 'var(--ok-soft)' : chosen ? 'var(--err-soft)' : undefined;
              return (
                <button
                  key={idx}
                  type="button"
                  className="btn"
                  style={{ justifyContent: 'flex-start', textAlign: 'left', borderRadius: 'var(--radius-md)', background: bg }}
                  onClick={() => setDqPick(idx)}
                >
                  <strong>{['A', 'B', 'C', 'D'][idx]}.</strong>&nbsp;{opt}
                </button>
              );
            })}
          </div>
          {dqPick !== null && (
            <div className="card-soft">
              <strong>
                {dqPick === dailyQ.correct_index
                  ? (prefs.lang === 'hi' ? '✓ जय श्रीराधाकृष्ण! साधु (सही उत्तर)' : prefs.lang === 'sa' ? '✓ जय श्रीराधाकृष्णः! साधु (सम्यक् उत्तरम्)' : '✓ Jai Shriradhakrishna! साधु (Correct)')
                  : (prefs.lang === 'hi' ? '✗ श्रीराधाकृष्ण — पुनः पश्यतु (गलत उत्तर)' : prefs.lang === 'sa' ? '✗ श्रीराधाकृष्णः — पुनः पश्यतु (असमीचीनम्)' : '✗ Shriradhakrishna — पुनः पश्यतु (Review)')}
              </strong>
              <p className="ink-2" style={{ marginTop: '0.25rem' }}>{dailyQ.explanation}</p>
            </div>
          )}
        </section>
      )}
    </div>
  );
};
