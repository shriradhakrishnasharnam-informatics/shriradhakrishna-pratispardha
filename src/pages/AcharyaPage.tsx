/*
 * Shriradhakrishnasharnam Informatics — Shriradhakrishna Software Ecosystem
 * Copyright (C) 2026 Shriradhakrishnasharnam Informatics
 * Founder: B. R. Shriradhakrishnasharnam
 * SPDX-License-Identifier: AGPL-3.0-or-later
 */

import React, { useState } from 'react';
import { useApp } from '../app/AppContext';
import { askAcharyaOffline, type AcharyaResponse } from '../services/acharya';
import { PhoneticInput } from '../components/PhoneticInput';

interface Msg {
  id: string;
  role: 'user' | 'acharya';
  text: string;
  citations?: AcharyaResponse['citations'];
  honestMissing?: boolean;
}

const SAMPLE_PROMPTS = [
  '6.1.87',
  '2.3.19',
  'भू धातु',
  'धर्म',
  'छन्दः धर्मक्षेत्रे कुरुक्षेत्रे समवेता युयुत्सवः',
  'ध्वनि',
];

export const AcharyaPage: React.FC = () => {
  const { data, allQuestions, prefs, navigate } = useApp();
  const [input, setInput] = useState('');
  const [messages, setMessages] = useState<Msg[]>([
    {
      id: 'welcome',
      role: 'acharya',
      text: 'जय श्रीराधाकृष्णः! अहम् आचार्यः — पूर्णतः ऑफ़लाइन, प्रमाण-सत्यापित संस्कृत सहायकः। सूत्रसङ्ख्या (यथा 6.1.87), धातुः, शब्दार्थः, छन्द-विश्लेषणम् अथवा प्रश्नविषयः पृच्छतु।',
    },
  ]);
  const [busy, setBusy] = useState(false);

  const send = async (queryText?: string) => {
    const q = (queryText ?? input).trim();
    if (!q || busy) return;
    setMessages((prev) => [...prev, { id: `u-${Date.now()}`, role: 'user', text: q }]);
    setInput('');
    setBusy(true);

    // Optional user-configured BYOK endpoint (strictly disabled by default)
    if (prefs.byokEnabled && prefs.byokEndpoint && prefs.byokKey) {
      try {
        const res = await fetch(prefs.byokEndpoint, {
          method: 'POST',
          headers: { 'Content-Type': 'application/json', Authorization: `Bearer ${prefs.byokKey}` },
          body: JSON.stringify({ model: 'gpt-4o-mini', messages: [{ role: 'user', content: q }] }),
        });
        if (res.ok) {
          const json = (await res.json()) as { choices?: Array<{ message?: { content?: string } }> };
          const reply = json.choices?.[0]?.message?.content;
          if (reply) {
            setMessages((prev) => [...prev, { id: `a-${Date.now()}`, role: 'acharya', text: reply, citations: [{ label: 'BYOK Response', detail: 'User-configured endpoint' }] }]);
            setBusy(false);
            return;
          }
        }
      } catch {
        // Fallback transparently to offline engine
      }
    }

    const ans = askAcharyaOffline(q, {
      sutras: data.sutras,
      dhatus: data.dhatus,
      kosha: data.kosha,
      guides: data.guides,
      questions: allQuestions,
    });
    setMessages((prev) => [
      ...prev,
      { id: `a-${Date.now()}`, role: 'acharya', text: ans.answer, citations: ans.citations, honestMissing: ans.honestMissing },
    ]);
    setBusy(false);
  };

  return (
    <div className="stack">
      <div className="hero-banner row-between">
        <div>
          <h2>आचार्यः · Offline Citation-Verified Assistant</h2>
          <p className="muted">100% deterministic local lookup across Aṣṭādhyāyī, 108 Dhātus, Koṣa, Topic Guides, Chandas & Q&A Bank. Never fabricates citations.</p>
        </div>
        <button type="button" className="btn btn-sm" onClick={() => navigate('settings')}>
          {prefs.byokEnabled ? 'BYOK Active' : 'Offline Mode (No Cloud)'}
        </button>
      </div>

      <div className="row">
        {SAMPLE_PROMPTS.map((p) => (
          <button key={p} type="button" className="chip" onClick={() => send(p)}>{p}</button>
        ))}
      </div>

      <div className="card stack" style={{ maxHeight: 520, overflowY: 'auto' }}>
        {messages.map((m) => (
          <div
            key={m.id}
            className="card-soft stack-sm"
            style={{
              alignSelf: m.role === 'user' ? 'flex-end' : 'flex-start',
              maxWidth: '88%',
              borderColor: m.role === 'user' ? 'var(--accent)' : m.honestMissing ? 'var(--warn)' : 'var(--border)',
            }}
          >
            <strong style={{ fontSize: '0.78rem' }}>{m.role === 'user' ? 'भवन्तः' : 'आचार्यः'}</strong>
            <div className="serif-verse" style={{ whiteSpace: 'pre-wrap', fontSize: '0.96rem' }}>{m.text}</div>
            {m.citations && m.citations.length > 0 && (
              <div className="row">
                {m.citations.map((c, i) => (
                  <span key={i} className="chip chip-soft" style={{ fontSize: '0.74rem' }}>{c.label}: {c.detail}</span>
                ))}
              </div>
            )}
          </div>
        ))}
      </div>

      <div className="card stack-sm">
        <PhoneticInput value={input} onChange={setInput} placeholder="Ask sūtra (6.1.87), verb root (भू), meaning, or meter scan…" />
        <div>
          <button type="button" className="btn btn-primary" disabled={busy} onClick={() => send()}>
            {busy ? 'अन्विष्यति…' : 'पृच्छतु (Ask Ācārya)'}
          </button>
        </div>
      </div>
    </div>
  );
};
