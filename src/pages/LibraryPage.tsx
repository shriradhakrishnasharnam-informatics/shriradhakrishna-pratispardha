/*
 * Shriradhakrishnasharnam Informatics — Shriradhakrishna Software Ecosystem
 * Copyright (C) 2026 Shriradhakrishnasharnam Informatics
 * Founder: B. R. Shriradhakrishnasharnam
 * SPDX-License-Identifier: AGPL-3.0-or-later
 */

import React, { useEffect, useState } from 'react';
import { useApp } from '../app/AppContext';
import { detectVerseMeterBadge } from '../utils/sanskrit/chandas';
import { renderScript } from '../utils/sanskrit/transliterate';
import { loadRemoteBook, loadRemoteCatalog, removeCachedBook, type CatalogBookMeta } from '../services/corpusLoader';
import { VangmayOfflinePanel } from '../components/VangmayOfflinePanel';
import type { BookEdition } from '../types/models';

export const LibraryPage: React.FC = () => {
  const { data, allBooks, prefs, openCitation, playAudio, addSRSCard, launchExam, allQuestions, refreshVault, toast, routeParam } = useApp();
  const [tab, setTab] = useState<'books' | 'courses' | 'monographs' | 'corpus'>(
    routeParam === 'courses' || routeParam === 'monographs' ? routeParam : 'books',
  );
  const [activeBook, setActiveBook] = useState<BookEdition | null>(null);
  const [secIdx, setSecIdx] = useState(0);
  const [activeCourseIdx, setActiveCourseIdx] = useState(0);
  const [courseQuizPick, setCourseQuizPick] = useState<number | null>(null);
  const [remoteCatalog, setRemoteCatalog] = useState<CatalogBookMeta[]>([]);
  const [loadingCorpus, setLoadingCorpus] = useState(false);

  useEffect(() => {
    if (!activeBook && allBooks.length) setActiveBook(allBooks[0]);
  }, [allBooks, activeBook]);

  useEffect(() => {
    if (routeParam === 'courses' || routeParam === 'monographs') setTab(routeParam);
    else if (routeParam) {
      const found = allBooks.find((b) => b.id === routeParam);
      if (found) { setActiveBook(found); setTab('books'); }
    }
  }, [routeParam, allBooks]);

  const fetchCatalog = async () => {
    setLoadingCorpus(true);
    try {
      const list = await loadRemoteCatalog(prefs.corpusSource);
      setRemoteCatalog(list);
      toast(`Loaded ${list.length} books from shriradhakrishna-sanskrit-vangmay catalog`);
    } catch {
      toast('Could not reach remote corpus (using offline cache)');
    } finally {
      setLoadingCorpus(false);
    }
  };

  const openRemote = async (meta: CatalogBookMeta) => {
    setLoadingCorpus(true);
    try {
      const edition = await loadRemoteBook(meta, prefs.corpusSource);
      await refreshVault();
      setActiveBook(edition);
      setSecIdx(0);
      setTab('books');
      toast(`Cached ${edition.title} offline`);
    } catch {
      toast(`Offline: could not fetch ${meta.title}`);
    } finally {
      setLoadingCorpus(false);
    }
  };

  const sec = activeBook?.sections[secIdx];
  const activeCourse = data.guidedCourses[activeCourseIdx];

  return (
    <div className="stack">
      <VangmayOfflinePanel />
      <div className="row-between">
        <h1>शास्त्र-काव्य-संग्रहः — Library, Courses &amp; Monographs</h1>
        <div className="row">
          {([
            ['books', 'Books & Reader'],
            ['courses', 'Guided Courses (6)'],
            ['monographs', 'Monographs (6)'],
            ['corpus', 'संस्कृत-वाङ्मय (97+)'],
          ] as const).map(([id, lbl]) => (
            <button key={id} type="button" className={`chip ${tab === id ? 'active' : ''}`} onClick={() => setTab(id)}>{lbl}</button>
          ))}
        </div>
      </div>

      {tab === 'books' && activeBook && (
        <div className="stack">
          <div className="row">
            {allBooks.map((b) => (
              <button key={b.id} type="button" className={`chip ${activeBook.id === b.id ? 'active' : ''}`} onClick={() => { setActiveBook(b); setSecIdx(0); }}>
                {b.title}
              </button>
            ))}
          </div>

          <section className="card stack">
            <div className="row-between">
              <div>
                <h2>{activeBook.title}</h2>
                <p className="muted">{activeBook.author} · {activeBook.genre} · {activeBook.sections.length} section(s)</p>
              </div>
              <div className="row">
                <button type="button" className="btn btn-sm" onClick={() => launchExam(`${activeBook.title} Practice`, allQuestions.slice(0, 15))}>
                  Generate Quiz
                </button>
                <button type="button" className="btn btn-sm" onClick={() => window.print()}>Print Chapter</button>
                {activeBook.id.startsWith('custom-') && (
                  <button type="button" className="btn btn-sm" onClick={async () => { await removeCachedBook(activeBook.id); await refreshVault(); setActiveBook(allBooks[0] ?? null); }}>Delete</button>
                )}
              </div>
            </div>

            <div className="row">
              {activeBook.sections.map((s, i) => (
                <button key={i} type="button" className={`chip ${i === secIdx ? 'active' : ''}`} onClick={() => setSecIdx(i)}>{s.name}</button>
              ))}
            </div>

            <div className="stack">
              {sec?.entries.map((entry, ei) => {
                const meter = detectVerseMeterBadge(entry.v);
                return (
                  <article key={ei} className="card-soft stack-sm">
                    <div className="row-between">
                      <div className="row">
                        <span className="chip chip-soft">§{entry.n}</span>
                        {meter && <span className="chip chip-secondary">{meter}</span>}
                      </div>
                      <div className="row">
                        <button type="button" className="btn btn-sm" onClick={() => playAudio(entry.v)}>🔊</button>
                        <button type="button" className="btn btn-sm" onClick={() => openCitation({ book_id: activeBook.id, work_title: activeBook.title, locus: entry.n, author: activeBook.author, excerpt_sa: entry.v })}>प्रमाण-लिङ्क</button>
                        <button type="button" className="btn btn-sm" onClick={() => addSRSCard('kanthapatha', entry.v, entry.bhavartha_hi ?? entry.bhavartha_en ?? '', `${activeBook.title} ${entry.n}`)}>+ SRS</button>
                      </div>
                    </div>
                    <p className="serif-verse">{renderScript(entry.v, prefs.script, prefs.stripVedicAccents)}</p>
                    {entry.padaccheda && <div className="muted" style={{ fontSize: '0.84rem' }}><strong>पदच्छेदः</strong> {entry.padaccheda}</div>}
                    {entry.anvaya && <div className="ink-2" style={{ fontSize: '0.88rem' }}><strong>अन्वयः</strong> {entry.anvaya}</div>}
                    {entry.bhavartha_hi && <p style={{ fontSize: '0.92rem' }}>{entry.bhavartha_hi}</p>}
                    {entry.bhavartha_en && <p className="muted" style={{ fontSize: '0.88rem' }}>{entry.bhavartha_en}</p>}
                    {entry.commentaries?.map((c, ci) => (
                      <div key={ci} className="card" style={{ padding: '0.7rem' }}>
                        <strong>{c.name}</strong> <span className="muted">({c.author})</span>
                        <p className="ink-2" style={{ fontSize: '0.88rem', marginTop: '0.2rem' }}>{c.text}</p>
                        {c.pratikas && (
                          <div className="row" style={{ marginTop: '0.35rem' }}>
                            {c.pratikas.map((pr, pi) => (
                              <button key={pi} type="button" className="chip chip-soft" onClick={() => openCitation({ work_title: `${activeBook.title} — ${c.name}`, locus: entry.n, excerpt_sa: pr.lemma, tika: pr.note })}>
                                प्रतीकं: {pr.lemma}
                              </button>
                            ))}
                          </div>
                        )}
                      </div>
                    ))}
                  </article>
                );
              })}
            </div>
          </section>
        </div>
      )}

      {tab === 'courses' && activeCourse && (
        <div className="stack">
          <div className="row">
            {data.guidedCourses.map((c, i) => (
              <button key={c.id} type="button" className={`chip ${i === activeCourseIdx ? 'active' : ''}`} onClick={() => { setActiveCourseIdx(i); setCourseQuizPick(null); }}>{c.title_sa}</button>
            ))}
          </div>
          <section className="card stack">
            <div>
              <h2>{activeCourse.title_sa} — {activeCourse.title_en}</h2>
              <p className="muted">{activeCourse.author}</p>
            </div>
            <div className="grid-2">
              {activeCourse.slides.map((sl, si) => (
                <div key={si} className="card-soft stack-sm">
                  <span className="chip chip-soft">{sl.key_term}</span>
                  <strong>{sl.title}</strong>
                  {sl.verse_sa && <p className="serif-verse">{renderScript(sl.verse_sa, prefs.script, prefs.stripVedicAccents)}</p>}
                  <p className="ink-2">{sl.explanation}</p>
                </div>
              ))}
            </div>
            {activeCourse.quiz.map((q, qi) => (
              <div key={qi} className="card-soft stack-sm">
                <strong>Checkpoint Quiz: {q.stem}</strong>
                <div className="grid-2">
                  {q.options.map((opt, oi) => (
                    <button key={oi} type="button" className="btn" style={{ justifyContent: 'flex-start', background: courseQuizPick === null ? undefined : oi === q.correct_index ? 'var(--ok-soft)' : courseQuizPick === oi ? 'var(--err-soft)' : undefined }} onClick={() => setCourseQuizPick(oi)}>{opt}</button>
                  ))}
                </div>
                {courseQuizPick !== null && <p className="ink-2">{q.explanation}</p>}
              </div>
            ))}
          </section>
        </div>
      )}

      {tab === 'monographs' && (
        <div className="stack">
          {data.monographs.map((m) => (
            <article key={m.id} className="card stack-sm">
              <div className="row-between">
                <div>
                  <h2>{m.title_sa}</h2>
                  <p className="muted">{m.title_en} · {m.author}</p>
                </div>
                <span className="chip chip-secondary">{m.domain}</span>
              </div>
              <p className="ink-2"><em>{m.abstract}</em></p>
              {m.sections.map((s, si) => (
                <div key={si}>
                  <h4>{s.heading}</h4>
                  <p className="ink-2">{s.body}</p>
                </div>
              ))}
              <div className="card-soft" style={{ fontSize: '0.8rem' }}>
                {m.footnotes.map((fn, fi) => <div key={fi}>{fn}</div>)}
              </div>
            </article>
          ))}
        </div>
      )}

      {tab === 'corpus' && (
        <section className="card stack">
          <div className="row-between">
            <div>
              <h2>sanskrit-sahitya Open Corpus Browser</h2>
              <p className="muted">Source: {prefs.corpusSource} · Lazy-loads books into IndexedDB on demand for 100% offline reading.</p>
            </div>
            <button type="button" className="btn btn-primary" disabled={loadingCorpus} onClick={fetchCatalog}>
              {loadingCorpus ? 'Loading…' : 'Load Live Catalog'}
            </button>
          </div>
          {remoteCatalog.length === 0 ? (
            <p className="muted">Tap "Load Live Catalog" when online to browse & cache the 97 classical Sanskrit texts from shriradhakrishnasharnam/sanskrit-sahitya.</p>
          ) : (
            <div className="grid-3">
              {remoteCatalog.slice(0, 97).map((item) => (
                <div key={item.id} className="card-soft stack-sm">
                  <strong style={{ fontFamily: 'var(--font-serif)' }}>{item.title}</strong>
                  <span className="muted" style={{ fontSize: '0.8rem' }}>{item.section} · {item.entry_count} entries</span>
                  <button type="button" className="btn btn-sm btn-primary" onClick={() => openRemote(item)}>Open & Cache Offline</button>
                </div>
              ))}
            </div>
          )}
        </section>
      )}
    </div>
  );
};
