/*
 * Shriradhakrishnasharnam Informatics — Shriradhakrishna Software Ecosystem
 * Copyright (C) 2026 Shriradhakrishnasharnam Informatics
 * Founder: B. R. Shriradhakrishnasharnam
 * SPDX-License-Identifier: AGPL-3.0-or-later
 */

import React, { useEffect, useMemo, useState } from 'react';
import { useApp } from '../app/AppContext';
import type { ScholarDraft, SlideDeck } from '../types/models';
import { scanPada } from '../utils/sanskrit/chandas';
import { SANDHI_RULES, joinSandhi } from '../utils/sanskrit/sandhi';
import { SHABDA_PARADIGMS } from '../utils/sanskrit/shabdaRupa';
import { renderScript } from '../utils/sanskrit/transliterate';
import { sanskritIncludes } from '../utils/sanskrit/normalizeSanskrit';
import { PANCHANG_CITIES, computePanchangam } from '../utils/panchangam';
import { vaultDelete, vaultGetAll, vaultPut } from '../services/vault';
import { loadRemoteAshtadhyayi } from '../services/corpusLoader';
import { PhoneticInput } from '../components/PhoneticInput';

type ToolTab = 'dhatu' | 'chandas' | 'sandhi' | 'ashtadhyayi' | 'shabda' | 'kosha' | 'lekhani' | 'slides' | 'panchang' | 'chronology';

const TOOL_TABS: Array<{ id: ToolTab; label: string }> = [
  { id: 'dhatu', label: '108 धातवः' },
  { id: 'chandas', label: 'छन्दः-विश्लेषकः' },
  { id: 'sandhi', label: 'सन्धि-प्रयोगशाला' },
  { id: 'ashtadhyayi', label: 'अष्टाध्यायी' },
  { id: 'shabda', label: 'शब्द-रूपाणि' },
  { id: 'kosha', label: 'कोशः' },
  { id: 'lekhani', label: 'लेखनी (Press)' },
  { id: 'slides', label: 'प्रस्तुति-पटलम्' },
  { id: 'panchang', label: 'पञ्चाङ्गम्' },
  { id: 'chronology', label: 'कालक्रमः' },
];

const CHRONOLOGY = [
  { period: 'c. 1500–800 BCE', work: 'ऋग्वेदः, यजुर्वेदः, सामवेदः, अथर्ववेदः, ब्राह्मणानि', note: 'Early Vedic Samhitā & Brāhmaṇa stratum' },
  { period: 'c. 800–400 BCE', work: 'मुख्य-उपनिषदः, वेदाङ्गानि, निरुक्तम् (यास्कः)', note: 'Philosophical inquiry & etymological linguistics' },
  { period: 'c. 5th c. BCE', work: 'अष्टाध्यायी (पाणिनिः)', note: 'c. 4,000 generative sūtras in 8 Adhyāyas' },
  { period: 'c. 3rd–2nd c. BCE', work: 'वार्तिकानि (कात्यायनः), महाभाष्यम् (पतञ्जलिः)', note: 'Trimuni Vyākaraṇa foundation' },
  { period: 'c. 2nd c. BCE–2nd c. CE', work: 'नाट्यशास्त्रम् (भरतः), अर्थशास्त्रम् (कौटिल्यः), ब्रह्मसूत्रम्', note: 'Poetics, statecraft & Vedānta sūtras' },
  { period: 'c. 4th–5th c. CE', work: 'कालिदासः (रघुवंशम्, मेघदूतम्, अभिज्ञानशाकुन्तलम्), अमरकोशः', note: 'Classical Golden Age of Kāvya & lexicography' },
  { period: 'c. 6th–7th c. CE', work: 'भारविः, बाणभट्टः (कादम्बरी, हर्षचरितम्), दण्डी, भामहः', note: 'Gadya-kāvya & Alaṅkāra foundations' },
  { period: 'c. 8th–11th c. CE', work: 'शङ्कराचार्यः, भवभूतिः, आनन्दवर्धनः, अभिनवगुप्तः, मम्मटः', note: 'Advaita, Dhvani, Rasa & Kāvyaprakāśa' },
  { period: 'c. 12th–17th c. CE', work: 'श्रीहर्षः, विश्वनाथः, अप्पयदीक्षितः, भट्टोजिदीक्षितः, पण्डितराज जगन्नाथः', note: 'Siddhānta-kaumudī & Rasagaṅgādhara' },
];

export const ToolsPage: React.FC = () => {
  const { data, prefs, updatePrefs, routeParam, consumeLekhaniInsert, addSRSCard, toast } = useApp();
  const [tab, setTab] = useState<ToolTab>('dhatu');

  // Dhātu Explorer
  const [dhatuQuery, setDhatuQuery] = useState('');
  const [dhatuFilter, setDhatuFilter] = useState<'all' | 'research' | 'dvikarmaka'>('all');
  const [selectedDhatuId, setSelectedDhatuId] = useState<string | null>(null);
  const [selectedLakara, setSelectedLakara] = useState('लट्');

  // Chandas
  const [chandasInput, setChandasInput] = useState('धर्मक्षेत्रे कुरुक्षेत्रे समवेता युयुत्सवः');
  const [forceEndGuru, setForceEndGuru] = useState(true);

  // Sandhi
  const [sandhiL, setSandhiL] = useState('विद्या');
  const [sandhiR, setSandhiR] = useState('आलयः');

  // Aṣṭādhyāyī
  const [sutraQuery, setSutraQuery] = useState('');
  const [remoteSutras, setRemoteSutras] = useState<Record<string, string> | null>(null);

  // Śabda-rūpa
  const [shabdaId, setShabdaId] = useState('rama');

  // Koṣa
  const [koshaQuery, setKoshaQuery] = useState('');

  // Lekhani (Writing Press)
  const [drafts, setDrafts] = useState<ScholarDraft[]>([]);
  const [draftTitle, setDraftTitle] = useState('नूतनं शोधपत्रम्');
  const [draftBody, setDraftBody] = useState('');
  const [activeDraftId, setActiveDraftId] = useState<string | null>(null);

  // Slides
  const [decks, setDecks] = useState<SlideDeck[]>([]);
  const [activeDeckId, setActiveDeckId] = useState<string | null>(null);
  const [slideIdx, setSlideIdx] = useState(0);
  const [presenting, setPresenting] = useState(false);

  // Handle routeParam jumps (e.g. from QuickJumpPalette or sendToLekhani)
  useEffect(() => {
    if (!routeParam) return;
    if (routeParam.startsWith('dhatu:')) {
      setTab('dhatu');
      setDhatuQuery(routeParam.slice(6));
    } else if (routeParam.startsWith('sutra:')) {
      setTab('ashtadhyayi');
      setSutraQuery(routeParam.slice(6));
    } else if (routeParam.startsWith('kosha:')) {
      setTab('kosha');
      setKoshaQuery(routeParam.slice(6));
    } else if (TOOL_TABS.some((t) => t.id === routeParam)) {
      setTab(routeParam as ToolTab);
    }
  }, [routeParam]);

  // Consume text sent from Thesis Frames / Citations into Lekhani
  useEffect(() => {
    const incoming = consumeLekhaniInsert();
    if (incoming) {
      setTab('lekhani');
      setDraftBody((prev) => (prev ? `${prev}\n\n${incoming}` : incoming));
      toast('Inserted into लेखनी');
    }
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [tab]);

  useEffect(() => {
    vaultGetAll<ScholarDraft>('drafts').then((rows) => setDrafts(rows.sort((a, b) => b.updatedAt - a.updatedAt)));
    vaultGetAll<SlideDeck>('slides').then((rows) => {
      if (rows.length) {
        setDecks(rows);
        setActiveDeckId(rows[0].id);
      } else {
        const seed: SlideDeck = {
          id: 'deck-seed-1',
          title: 'ध्वनि-सिद्धान्तः — परिचयः',
          updatedAt: Date.now(),
          slides: [
            { id: 's1', kind: 'title', heading: 'काव्यस्यात्मा ध्वनिः', body: 'आनन्दवर्धनविरचित ध्वन्यालोक-आधारित व्याख्यानम्' },
            { id: 's2', kind: 'verse', heading: 'कारिका १.१', body: 'काव्यस्यात्मा ध्वनिरिति बुधैर्यः समाम्नातपूर्वः।', citation: 'ध्वन्यालोकः 1.1' },
            { id: 's3', kind: 'bullets', heading: 'ध्वनेः त्रिविधं स्वरूपम्', body: '• वस्तुध्वनिः\n• अलङ्कारध्वनिः\n• रसध्वनिः (सर्वश्रेष्ठः)' },
          ],
        };
        setDecks([seed]);
        setActiveDeckId(seed.id);
      }
    });
  }, []);

  const filteredDhatus = useMemo(() => {
    return data.dhatus.filter((d) => {
      if (dhatuFilter === 'research' && !d.is_research) return false;
      if (dhatuFilter === 'dvikarmaka' && !d.is_dvikarmaka) return false;
      if (dhatuQuery && !sanskritIncludes(`${d.root} ${d.aupadeshik} ${d.meaning_hi} ${d.meaning_en} ${d.meaning_sa}`, dhatuQuery)) return false;
      return true;
    });
  }, [data.dhatus, dhatuFilter, dhatuQuery]);

  const activeDhatu = filteredDhatus.find((d) => d.id === selectedDhatuId) ?? filteredDhatus[0] ?? null;
  const chandasRes = useMemo(() => scanPada(chandasInput, forceEndGuru), [chandasInput, forceEndGuru]);
  const sandhiRes = useMemo(() => joinSandhi(sandhiL, sandhiR), [sandhiL, sandhiR]);
  const activeShabda = SHABDA_PARADIGMS.find((s) => s.id === shabdaId) ?? SHABDA_PARADIGMS[0];
  const filteredSutras = useMemo(() => {
    return data.sutras.filter((s) => !sutraQuery || s.id.includes(sutraQuery) || sanskritIncludes(`${s.text} ${s.topic} ${s.gloss_hi} ${s.gloss_en}`, sutraQuery));
  }, [data.sutras, sutraQuery]);
  const filteredKosha = useMemo(() => {
    return data.kosha.filter((k) => !koshaQuery || sanskritIncludes(`${k.word} ${k.meaning_hi} ${k.meaning_en} ${k.varga}`, koshaQuery));
  }, [data.kosha, koshaQuery]);
  const panchang = useMemo(() => computePanchangam(new Date(), prefs.panchangCity), [prefs.panchangCity]);

  const saveDraft = async () => {
    const id = activeDraftId ?? `draft-${Date.now().toString(36)}`;
    const row: ScholarDraft = { id, title: draftTitle.trim() || 'Untitled Draft', content: draftBody, updatedAt: Date.now() };
    await vaultPut('drafts', row);
    const all = await vaultGetAll<ScholarDraft>('drafts');
    setDrafts(all.sort((a, b) => b.updatedAt - a.updatedAt));
    setActiveDraftId(id);
    toast('Draft saved offline in Vault');
  };

  const downloadDraftMd = () => {
    const blob = new Blob([`# ${draftTitle}\n\n${draftBody}\n`], { type: 'text/markdown;charset=utf-8' });
    const a = document.createElement('a');
    a.href = URL.createObjectURL(blob);
    a.download = `${draftTitle.slice(0, 28).replace(/\s+/g, '-') || 'lekhani'}.md`;
    a.click();
    URL.revokeObjectURL(a.href);
  };

  const activeDeck = decks.find((d) => d.id === activeDeckId) ?? decks[0] ?? null;

  const saveDeck = async (nextDeck: SlideDeck) => {
    await vaultPut('slides', nextDeck);
    setDecks((prev) => prev.map((d) => (d.id === nextDeck.id ? nextDeck : d)));
    toast('Slide deck saved');
  };

  return (
    <div className="stack">
      <div className="hero-banner">
        <h2>प्रयोगशाला एवं सन्दर्भः · Reference & Labs</h2>
        <p className="muted">10 offline scholarly utilities — 108 Dhātus across 10 Lakāras, Chandas Analyzer, Sandhi Lab, Aṣṭādhyāyī, Śabda-rūpa, Koṣa, लेखनी Press, Lecture Slides, Pañcāṅgam & Chronology.</p>
      </div>

      <div className="row no-print">
        {TOOL_TABS.map((t) => (
          <button key={t.id} type="button" className={`chip ${tab === t.id ? 'active' : ''}`} onClick={() => setTab(t.id)}>
            {t.label}
          </button>
        ))}
      </div>

      {/* 1. 108 Dhātus */}
      {tab === 'dhatu' && (
        <div className="split-lab">
          <div className="card stack-sm">
            <input className="input" value={dhatuQuery} onChange={(e) => setDhatuQuery(e.target.value)} placeholder="Search √root / meaning…" />
            <div className="row">
              {(['all', 'research', 'dvikarmaka'] as const).map((f) => (
                <button key={f} type="button" className={`chip ${dhatuFilter === f ? 'active' : ''}`} onClick={() => setDhatuFilter(f)}>
                  {f === 'all' ? `All (${data.dhatus.length})` : f === 'research' ? 'Research Verbs' : 'Dvikarmaka'}
                </button>
              ))}
            </div>
            <div style={{ maxHeight: 480, overflowY: 'auto' }} className="stack-sm">
              {filteredDhatus.map((d) => (
                <button
                  key={d.id}
                  type="button"
                  className={`btn btn-sm ${activeDhatu?.id === d.id ? 'btn-primary' : ''}`}
                  style={{ justifyContent: 'space-between', borderRadius: 'var(--radius-md)' }}
                  onClick={() => setSelectedDhatuId(d.id)}
                >
                  <span>√{d.root} ({d.aupadeshik}) · ग{d.gana}</span>
                  <span style={{ fontSize: '0.76rem', opacity: 0.85 }}>{d.meaning_en}</span>
                </button>
              ))}
            </div>
          </div>

          {activeDhatu && (
            <div className="card stack">
              <div className="row-between">
                <div>
                  <h3>√{activeDhatu.root} ({activeDhatu.aupadeshik})</h3>
                  <div className="muted" style={{ fontSize: '0.86rem' }}>
                    गणः {activeDhatu.gana} · {activeDhatu.pada} · {activeDhatu.meaning_sa} / {activeDhatu.meaning_hi} / {activeDhatu.meaning_en}
                  </div>
                </div>
                <button
                  type="button"
                  className="btn btn-sm btn-primary"
                  onClick={() => addSRSCard('grammar', `√${activeDhatu.root} (${activeDhatu.aupadeshik})`, `${activeDhatu.meaning_hi} · ${activeDhatu.lakaras['लट्']?.['3s'] ?? ''}`, `Gaṇa ${activeDhatu.gana}`)}
                >
                  + SRS
                </button>
              </div>
              <div className="row">
                {Object.keys(activeDhatu.lakaras).map((lk) => (
                  <button key={lk} type="button" className={`chip ${selectedLakara === lk ? 'active' : ''}`} onClick={() => setSelectedLakara(lk)}>{lk}</button>
                ))}
              </div>
              {activeDhatu.lakaras[selectedLakara] && (
                <div className="table-scroll">
                  <table className="data-table">
                    <thead><tr><th>पुरुषः</th><th>एकवचनम्</th><th>द्विवचनम्</th><th>बहुवचनम्</th></tr></thead>
                    <tbody>
                      <tr>
                        <th>प्रथमपुरुषः</th>
                        <td>{renderScript(activeDhatu.lakaras[selectedLakara]['3s'], prefs.script)}</td>
                        <td>{renderScript(activeDhatu.lakaras[selectedLakara]['3d'], prefs.script)}</td>
                        <td>{renderScript(activeDhatu.lakaras[selectedLakara]['3p'], prefs.script)}</td>
                      </tr>
                      <tr>
                        <th>मध्यमपुरुषः</th>
                        <td>{renderScript(activeDhatu.lakaras[selectedLakara]['2s'], prefs.script)}</td>
                        <td>{renderScript(activeDhatu.lakaras[selectedLakara]['2d'], prefs.script)}</td>
                        <td>{renderScript(activeDhatu.lakaras[selectedLakara]['2p'], prefs.script)}</td>
                      </tr>
                      <tr>
                        <th>उत्तमपुरुषः</th>
                        <td>{renderScript(activeDhatu.lakaras[selectedLakara]['1s'], prefs.script)}</td>
                        <td>{renderScript(activeDhatu.lakaras[selectedLakara]['1d'], prefs.script)}</td>
                        <td>{renderScript(activeDhatu.lakaras[selectedLakara]['1p'], prefs.script)}</td>
                      </tr>
                    </tbody>
                  </table>
                </div>
              )}
              <div className="grid-3">
                <div className="card-soft"><strong>कर्मवाच्य</strong><div>{activeDhatu.passive}</div></div>
                <div className="card-soft"><strong>णिजन्त (Causative)</strong><div>{activeDhatu.causative}</div></div>
                <div className="card-soft"><strong>सन्नन्त (Desiderative)</strong><div>{activeDhatu.desiderative}</div></div>
              </div>
              <div className="card-soft stack-sm">
                <strong>कृदन्त-रूपाणि (9 Kṛdantas)</strong>
                <div className="row" style={{ fontSize: '0.86rem' }}>
                  {Object.entries(activeDhatu.krdantas).map(([k, v]) => (
                    <span key={k} className="chip">{k}: {v}</span>
                  ))}
                </div>
              </div>
              <div className="card-soft muted" style={{ fontSize: '0.86rem' }}>
                <strong>प्रक्रिया एवं सूत्राणि:</strong> {activeDhatu.prakriya_note} · {activeDhatu.sutras.join(', ')}
              </div>
            </div>
          )}
        </div>
      )}

      {/* 2. Chandas Analyzer */}
      {tab === 'chandas' && (
        <div className="card stack">
          <h3>छन्दः-विश्लेषकः (Laghu–Guru Scansion & Gaṇa Detector)</h3>
          <textarea className="textarea" value={chandasInput} onChange={(e) => setChandasInput(e.target.value)} placeholder="एकं पादं लिखतु (Devanāgarī or IAST)…" />
          <div className="row">
            <label className="chip">
              <input type="checkbox" checked={forceEndGuru} onChange={(e) => setForceEndGuru(e.target.checked)} /> पादान्ते विकल्पेन गुरुः
            </label>
            <button type="button" className="btn btn-sm" onClick={() => setChandasInput('कश्चित्कान्ताविरहगुरुणा स्वाधिकारात्प्रमत्तः')}>मन्दाक्रान्ता</button>
            <button type="button" className="btn btn-sm" onClick={() => setChandasInput('उदेति सविता ताम्रस्ताम्र एवास्तमेति च')}>अनुष्टुप्</button>
            <button type="button" className="btn btn-sm" onClick={() => setChandasInput('वागर्थाविव सम्पृक्तौ वागर्थप्रतिपत्तये')}>अनुष्टुप् (रघुवंश)</button>
          </div>
          <div className="grid-4">
            <div className="card-soft"><strong>{chandasRes.aksharas}</strong><div className="muted">अक्षराणि (Syllables)</div></div>
            <div className="card-soft"><strong>{chandasRes.matras}</strong><div className="muted">मात्राः (Morae)</div></div>
            <div className="card-soft"><strong>{chandasRes.ganas.join('-') || '—'}</strong><div className="muted">गण-क्रमः</div></div>
            <div className="card-soft"><strong className="mono">{chandasRes.pattern}</strong><div className="muted">L / G Pattern</div></div>
          </div>
          <div className="meter-bar">
            {chandasRes.syllables.map((s, i) => (
              <div key={i} className={`syl-chip ${s.weight}`} title={s.reason}>
                <span className="syl-mark">{s.weight === 'G' ? 'S' : '।'}</span>
                <span>{s.text}</span>
              </div>
            ))}
          </div>
          <div className="card-soft stack-sm">
            <strong>Matched Meters ({chandasRes.matchedMeters.length}):</strong>
            {chandasRes.matchedMeters.length ? chandasRes.matchedMeters.map((m) => (
              <div key={m.name}><strong>{m.name} ({m.english})</strong> — <span className="muted">{m.lakshan}</span></div>
            )) : <span className="muted">Enter a complete single pāda to match exact classical meters.</span>}
          </div>
        </div>
      )}

      {/* 3. Sandhi Lab */}
      {tab === 'sandhi' && (
        <div className="stack">
          <div className="card stack">
            <h3>सन्धि-प्रयोगशाला (Forward Joiner + Pāṇinian Rules)</h3>
            <div className="grid-2">
              <input className="input" value={sandhiL} onChange={(e) => setSandhiL(e.target.value)} placeholder="पूर्वपदम् (e.g. विद्या)" />
              <input className="input" value={sandhiR} onChange={(e) => setSandhiR(e.target.value)} placeholder="उत्तरपदम् (e.g. आलयः)" />
            </div>
            <div className="card-soft stack-sm">
              <div className="serif-verse" style={{ fontSize: '1.35rem' }}><strong>{sandhiRes.joined}</strong></div>
              <div className="muted">{sandhiRes.rule} {sandhiRes.sutra && `· अष्टाध्यायी ${sandhiRes.sutra}`}</div>
            </div>
          </div>
          <div className="grid-2">
            {SANDHI_RULES.map((r) => (
              <div key={r.id} className="card stack-sm">
                <div className="row-between"><strong>{r.name_sa}</strong><span className="chip chip-soft">{r.sutra}</span></div>
                <div className="muted" style={{ fontSize: '0.84rem' }}>{r.sutra_text} · {r.formula}</div>
                <div className="row">
                  {r.examples.map((ex) => (
                    <button key={ex.joined} type="button" className="btn btn-sm" onClick={() => { setSandhiL(ex.left); setSandhiR(ex.right); }}>
                      {ex.left} + {ex.right} = {ex.joined}
                    </button>
                  ))}
                </div>
              </div>
            ))}
          </div>
        </div>
      )}

      {/* 4. Aṣṭādhyāyī */}
      {tab === 'ashtadhyayi' && (
        <div className="card stack">
          <div className="row-between">
            <h3>अष्टाध्यायी-सूत्रकोशः</h3>
            <button
              type="button"
              className="btn btn-sm"
              onClick={async () => {
                toast('Loading full ~4,000 sūtras from sanskrit-sahitya…');
                const full = await loadRemoteAshtadhyayi(prefs.corpusSource);
                if (full) {
                  setRemoteSutras(full);
                  toast(`Loaded ${Object.keys(full).length} sūtras offline!`);
                } else {
                  toast('Offline / source unreachable — showing bundled core.');
                }
              }}
            >
              Load Full 4,000 Sūtras
            </button>
          </div>
          <input className="input" value={sutraQuery} onChange={(e) => setSutraQuery(e.target.value)} placeholder="Search 1.1.1, 6.1.87, वृद्धि, गुण…" />
          {remoteSutras && sutraQuery && (
            <div className="card-soft stack-sm">
              <strong>Full Corpus Matches:</strong>
              {Object.entries(remoteSutras).filter(([id, tx]) => id.includes(sutraQuery) || sanskritIncludes(tx, sutraQuery)).slice(0, 12).map(([id, tx]) => (
                <div key={id}><span className="mono chip">{id}</span> {tx}</div>
              ))}
            </div>
          )}
          <div className="stack-sm">
            {filteredSutras.slice(0, 60).map((s) => (
              <div key={s.id} className="card-soft stack-sm">
                <div className="row-between">
                  <strong><span className="mono">{s.id}</span> · {renderScript(s.text, prefs.script)}</strong>
                  <span className="chip">{s.topic}</span>
                </div>
                <div style={{ fontSize: '0.86rem' }}>{s.gloss_hi} · <span className="muted">{s.gloss_en}</span></div>
                <div className="muted" style={{ fontSize: '0.8rem' }}>उदाहरणम्: {s.example}</div>
              </div>
            ))}
          </div>
        </div>
      )}

      {/* 5. Śabda-rūpa */}
      {tab === 'shabda' && (
        <div className="card stack">
          <div className="row">
            {SHABDA_PARADIGMS.map((s) => (
              <button key={s.id} type="button" className={`chip ${shabdaId === s.id ? 'active' : ''}`} onClick={() => setShabdaId(s.id)}>
                {s.stem} ({s.gender})
              </button>
            ))}
          </div>
          <h3>{activeShabda.stem} — {activeShabda.ending} ({activeShabda.gender}) · {activeShabda.meaning}</h3>
          <div className="table-scroll">
            <table className="data-table">
              <thead><tr><th>विभक्तिः</th><th>एकवचनम्</th><th>द्विवचनम्</th><th>बहुवचनम्</th></tr></thead>
              <tbody>
                {activeShabda.cases.map(([v, e, d, b]) => (
                  <tr key={v}><th>{v}</th><td>{renderScript(e, prefs.script)}</td><td>{renderScript(d, prefs.script)}</td><td>{renderScript(b, prefs.script)}</td></tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      )}

      {/* 6. Koṣa */}
      {tab === 'kosha' && (
        <div className="card stack">
          <h3>एकीकृत-कोशः (Amarakoṣa · Core Lexicon)</h3>
          <input className="input" value={koshaQuery} onChange={(e) => setKoshaQuery(e.target.value)} placeholder="Search word / meaning (Devanāgarī, IAST, English)…" />
          <div className="table-scroll">
            <table className="data-table">
              <thead><tr><th>पदम्</th><th>लिङ्गम् / वर्गः</th><th>हिन्दी</th><th>English</th><th>संस्कृतम्</th></tr></thead>
              <tbody>
                {filteredKosha.slice(0, 80).map((k, i) => (
                  <tr key={`${k.word}-${i}`}>
                    <td><strong>{renderScript(k.word, prefs.script)}</strong></td>
                    <td>{k.gender} · {k.varga}</td>
                    <td>{k.meaning_hi}</td>
                    <td>{k.meaning_en}</td>
                    <td>{k.meaning_sa}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      )}

      {/* 7. लेखनी Writing Studio */}
      {tab === 'lekhani' && (
        <div className="split-lab">
          <div className="card stack">
            <div className="row-between">
              <h3>लेखनी — Authoring & Print Press</h3>
              <div className="row no-print">
                <button type="button" className="btn btn-sm btn-primary" onClick={saveDraft}>Save</button>
                <button type="button" className="btn btn-sm" onClick={downloadDraftMd}>Export .md</button>
                <button type="button" className="btn btn-sm" onClick={() => window.print()}>Print A4</button>
              </div>
            </div>
            <input className="input" value={draftTitle} onChange={(e) => setDraftTitle(e.target.value)} placeholder="Title…" />
            <PhoneticInput multiline value={draftBody} onChange={setDraftBody} placeholder="Write thesis draft, śloka notes, or Sanskrit essay…" />
            <div className="card-soft serif-verse" style={{ whiteSpace: 'pre-wrap' }}>
              <strong style={{ display: 'block', marginBottom: '0.35rem' }}>{draftTitle}</strong>
              {draftBody || 'Live manuscript preview appears here.'}
            </div>
          </div>
          <div className="card stack-sm no-print">
            <h4>Saved Drafts ({drafts.length})</h4>
            <button type="button" className="btn btn-sm" onClick={() => { setActiveDraftId(null); setDraftTitle('नूतनं शोधपत्रम्'); setDraftBody(''); }}>+ New Draft</button>
            {drafts.map((d) => (
              <div key={d.id} className="card-soft row-between">
                <button type="button" className="btn btn-sm" style={{ border: 0, background: 'transparent' }} onClick={() => { setActiveDraftId(d.id); setDraftTitle(d.title); setDraftBody(d.content); }}>
                  {d.title}
                </button>
                <button type="button" className="btn btn-sm" onClick={async () => { await vaultDelete('drafts', d.id); setDrafts((p) => p.filter((x) => x.id !== d.id)); }}>✕</button>
              </div>
            ))}
          </div>
        </div>
      )}

      {/* 8. प्रस्तुति-पटलम् Lecture Slide Studio */}
      {tab === 'slides' && activeDeck && (
        <div className="card stack">
          <div className="row-between no-print">
            <h3>प्रस्तुति-पटलम् — {activeDeck.title}</h3>
            <div className="row">
              <button type="button" className="btn btn-sm" onClick={() => setPresenting((v) => !v)}>{presenting ? 'Exit Fullscreen' : 'Present'}</button>
              <button type="button" className="btn btn-sm" onClick={() => window.print()}>Print Slides</button>
              <button
                type="button"
                className="btn btn-sm btn-primary"
                onClick={() => {
                  const nextSlide = { id: `sl-${Date.now()}`, kind: 'bullets' as const, heading: 'नूतन-पृष्ठम्', body: '• बिन्दुः १\n• बिन्दुः २' };
                  saveDeck({ ...activeDeck, slides: [...activeDeck.slides, nextSlide], updatedAt: Date.now() });
                  setSlideIdx(activeDeck.slides.length);
                }}
              >
                + Slide
              </button>
            </div>
          </div>
          {(() => {
            const sl = activeDeck.slides[slideIdx] ?? activeDeck.slides[0];
            return (
              <div className="card-soft stack" style={{ padding: presenting ? '3rem 2rem' : '1.5rem', minHeight: presenting ? 360 : 210, justifyContent: 'center' }}>
                <h2 style={{ textAlign: 'center' }}>{sl.heading}</h2>
                <p className="serif-verse" style={{ whiteSpace: 'pre-wrap', textAlign: sl.kind === 'bullets' ? 'left' : 'center' }}>{sl.body}</p>
                {sl.citation && <div className="muted" style={{ textAlign: 'center' }}>{sl.citation}</div>}
              </div>
            );
          })()}
          <div className="row-between no-print">
            <button type="button" className="btn btn-sm" disabled={slideIdx === 0} onClick={() => setSlideIdx((i) => Math.max(0, i - 1))}>← Prev</button>
            <span className="muted">Slide {slideIdx + 1} / {activeDeck.slides.length}</span>
            <button type="button" className="btn btn-sm" disabled={slideIdx >= activeDeck.slides.length - 1} onClick={() => setSlideIdx((i) => i + 1)}>Next →</button>
          </div>
        </div>
      )}

      {/* 9. Pañcāṅgam */}
      {tab === 'panchang' && (
        <div className="card stack">
          <div className="row-between">
            <h3>आज का पञ्चाङ्गम् · Offline Astronomical Reference</h3>
            <select className="select" style={{ width: 'auto' }} value={prefs.panchangCity} onChange={(e) => updatePrefs({ panchangCity: e.target.value })}>
              {PANCHANG_CITIES.map((c) => <option key={c.id} value={c.id}>{c.name_hi} ({c.name_en})</option>)}
            </select>
          </div>
          <div className="grid-4">
            <div className="card-soft"><strong>वि.सं. {panchang.vikramSamvat}</strong><div className="muted">{panchang.samvatsara}</div></div>
            <div className="card-soft"><strong>{panchang.masa}</strong><div className="muted">{panchang.paksha}</div></div>
            <div className="card-soft"><strong>{panchang.tithi}</strong><div className="muted">{panchang.vara_sa}</div></div>
            <div className="card-soft"><strong>{panchang.nakshatra}</strong><div className="muted">योगः {panchang.yoga}</div></div>
            <div className="card-soft"><strong>करणम्: {panchang.karana}</strong><div className="muted">Location: {panchang.city.name_en}</div></div>
            <div className="card-soft"><strong>सूर्योदयः {panchang.sunrise}</strong><div className="muted">सूर्यास्तः {panchang.sunset} (IST)</div></div>
          </div>
          <a className="btn btn-primary btn-sm" style={{ alignSelf: 'flex-start' }} href="https://shriradhakrishnasharnam-informatics.github.io/shriradhakrishna-panchangam/" target="_blank" rel="noreferrer">
            Open Full Companion: Shriradhakrishna Panchangam →
          </a>
        </div>
      )}

      {/* 10. Chronology */}
      {tab === 'chronology' && (
        <div className="card stack">
          <h3>संस्कृत-साहित्य-कालक्रमः (Historical Timeline)</h3>
          <div className="stack-sm">
            {CHRONOLOGY.map((c) => (
              <div key={c.period} className="card-soft row-between">
                <div>
                  <span className="chip chip-soft mono">{c.period}</span>
                  <div style={{ fontWeight: 700, marginTop: '0.25rem' }}>{c.work}</div>
                  <div className="muted" style={{ fontSize: '0.84rem' }}>{c.note}</div>
                </div>
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  );
};
