/*
 * Shriradhakrishnasharnam Informatics — Shriradhakrishna Software Ecosystem
 * Copyright (C) 2026 Shriradhakrishnasharnam Informatics
 * Founder: B. R. Shriradhakrishnasharnam
 * SPDX-License-Identifier: AGPL-3.0-or-later
 */

import React, { useEffect, useState } from 'react';
import { useApp } from '../app/AppContext';

export const AudioReciterBar: React.FC = () => {
  const { audioText, stopAudio } = useApp();
  const [speed, setSpeed] = useState(0.95);
  const [loop, setLoop] = useState(false);
  const [speaking, setSpeaking] = useState(false);
  const supported = typeof window !== 'undefined' && 'speechSynthesis' in window;

  useEffect(() => {
    if (!audioText || !supported) return;
    window.speechSynthesis.cancel();
    const utter = new SpeechSynthesisUtterance(audioText);
    const voices = window.speechSynthesis.getVoices();
    const pick = voices.find((v) => v.lang.startsWith('sa')) || voices.find((v) => v.lang.startsWith('hi'));
    if (pick) utter.voice = pick;
    utter.lang = pick?.lang || 'hi-IN';
    utter.rate = speed;
    utter.onstart = () => setSpeaking(true);
    utter.onend = () => {
      setSpeaking(false);
      if (loop && audioText) window.speechSynthesis.speak(utter);
    };
    window.speechSynthesis.speak(utter);
    return () => {
      window.speechSynthesis.cancel();
      setSpeaking(false);
    };
  }, [audioText, speed, loop, supported]);

  if (!audioText) return null;

  return (
    <div
      className="card row-between no-print"
      style={{
        position: 'fixed', bottom: 72, right: 16, left: 16, maxWidth: 520, margin: '0 auto',
        zIndex: 55, boxShadow: 'var(--shadow-lg)', padding: '0.65rem 0.9rem',
      }}
    >
      <div style={{ minWidth: 0, flex: 1 }}>
        <strong style={{ fontSize: '0.82rem' }}>{supported ? (speaking ? 'श्रवण-पाठः प्रचलति…' : 'श्रवण-पाठः') : 'SpeechSynthesis unavailable in this browser'}</strong>
        <div className="muted" style={{ fontSize: '0.78rem', overflow: 'hidden', textOverflow: 'ellipsis', whiteSpace: 'nowrap' }}>{audioText}</div>
      </div>
      <select className="select" style={{ width: 'auto', minHeight: 34, padding: '0.2rem 0.5rem' }} value={speed} onChange={(e) => setSpeed(Number(e.target.value))}>
        <option value={0.75}>0.75×</option>
        <option value={0.95}>1.0×</option>
        <option value={1.2}>1.2×</option>
        <option value={1.5}>1.5×</option>
      </select>
      <button type="button" className={`chip ${loop ? 'active' : ''}`} onClick={() => setLoop((v) => !v)}>Loop</button>
      <button type="button" className="btn btn-sm" onClick={() => { if (supported) window.speechSynthesis.cancel(); stopAudio(); }}>✕</button>
    </div>
  );
};
