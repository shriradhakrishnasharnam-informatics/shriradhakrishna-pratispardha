/*
 * Shriradhakrishnasharnam Informatics — Shriradhakrishna Software Ecosystem
 * Copyright (C) 2026 Shriradhakrishnasharnam Informatics
 * Founder: B. R. Shriradhakrishnasharnam
 * SPDX-License-Identifier: AGPL-3.0-or-later
 */

import type { BookEdition, BookSection } from '../types/models';
import { sanitizePlainText } from './sanitize';

const HEADING_RX =
  /^\s*(?:॥\s*)?((?:बाल|अयोध्या|अरण्य|किष्किन्धा|सुन्दर|युद्ध|उत्तर)?काण्डः?|सर्गः|अध्यायः|पर्व|उल्लासः|प्रकरणम्|अङ्कः|परिच्छेदः|पादः)\s*[\d०-९\-.।॥\s]*.*$/;

/**
 * Smartly parses classical Sanskrit .txt files (e.g., Valmik ramayan.txt)
 * by detecting section headings and danda-terminated verses.
 */
export function parseTxtToBook(text: string, fallbackTitle: string): BookEdition {
  const clean = text.normalize('NFC').replace(/\r\n/g, '\n');
  const sections: BookSection[] = [];
  let curName = 'प्रारम्भः';
  let curEntries: BookSection['entries'] = [];
  let buf: string[] = [];
  let verseNo = 1;

  const flush = () => {
    const joined = buf.map((x) => x.trim()).filter(Boolean).join(' ').trim();
    buf = [];
    if (!joined) return;
    const m = joined.match(/॥\s*([\d०-९.]+)\s*॥\s*$/);
    curEntries.push({ n: m ? m[1] : String(verseNo), v: sanitizePlainText(joined, 4000) });
    verseNo += 1;
  };

  for (const raw of clean.split('\n')) {
    const line = raw.trim();
    if (!line) {
      flush();
      continue;
    }
    if (line.length < 90 && HEADING_RX.test(line)) {
      flush();
      if (curEntries.length) {
        sections.push({ name: curName, entries: curEntries });
        curEntries = [];
      }
      curName = sanitizePlainText(line.replace(/[।॥]+/g, ''), 120) || `खण्डः ${sections.length + 1}`;
      verseNo = 1;
      continue;
    }
    buf.push(line);
    if (line.includes('॥')) flush();
  }
  flush();
  if (curEntries.length) sections.push({ name: curName, entries: curEntries });

  const id = `custom-${fallbackTitle.toLowerCase().replace(/[^a-z0-9]+/g, '-').slice(0, 32)}-${Date.now().toString(36)}`;
  return {
    id,
    title: sanitizePlainText(fallbackTitle, 120),
    title_en: sanitizePlainText(fallbackTitle, 120),
    author: 'Imported Classical Text',
    genre: 'itihasa',
    domain: 'itihasa-purana',
    sections: sections.length ? sections : [{ name: 'पाठः', entries: [{ n: '1', v: sanitizePlainText(clean, 4000) }] }],
  };
}

/**
 * Adaptive parser for both flat ({title, data: [{n,v}]}) and nested ({sections}) book JSONs.
 */
export function parseJsonToBook(raw: unknown, fallbackId: string, fallbackTitle: string): BookEdition {
  const obj = (raw && typeof raw === 'object' ? raw : {}) as Record<string, unknown>;
  const title = sanitizePlainText(obj.title ?? fallbackTitle, 160) || fallbackTitle;
  const author = sanitizePlainText(obj.author ?? 'प्राचीन आचार्यः', 120);

  let sections: BookSection[] = [];
  if (Array.isArray(obj.sections)) {
    sections = obj.sections.map((s, si) => {
      const so = s as Record<string, unknown>;
      const entries = Array.isArray(so.entries)
        ? so.entries.map((e, ei) => {
            const eo = e as Record<string, unknown>;
            return {
              n: sanitizePlainText(String(eo.n ?? eo.verse ?? ei + 1), 30),
              v: sanitizePlainText(eo.v ?? eo.text ?? '', 4000),
              padaccheda: eo.padaccheda ? sanitizePlainText(eo.padaccheda, 2000) : undefined,
              anvaya: eo.anvaya ? sanitizePlainText(eo.anvaya, 2000) : undefined,
              bhavartha_hi: eo.bhavartha_hi ? sanitizePlainText(eo.bhavartha_hi, 3000) : undefined,
              bhavartha_en: eo.bhavartha_en ? sanitizePlainText(eo.bhavartha_en, 3000) : undefined,
            };
          })
        : [];
      return { name: sanitizePlainText(so.name ?? `खण्डः ${si + 1}`, 120), entries };
    });
  } else if (Array.isArray(obj.data)) {
    const entries = obj.data
      .map((e, ei) => {
        const eo = e as Record<string, unknown>;
        return {
          n: sanitizePlainText(String(eo.n ?? eo.verse ?? ei + 1), 30),
          v: sanitizePlainText(eo.v ?? eo.text ?? '', 4000),
        };
      })
      .filter((e) => e.v.length > 0);
    // Chunk large flat books into readable chapters of 40 verses
    const chunkSize = 40;
    for (let i = 0; i < entries.length; i += chunkSize) {
      const slice = entries.slice(i, i + chunkSize);
      sections.push({
        name: entries.length > chunkSize ? `भागः ${Math.floor(i / chunkSize) + 1} (${slice[0].n}–${slice[slice.length - 1].n})` : 'सम्पूर्णपाठः',
        entries: slice,
      });
    }
  } else if (Array.isArray(raw)) {
    const entries = raw.map((e, ei) => {
      const eo = e as Record<string, unknown>;
      return {
        n: sanitizePlainText(String(eo.n ?? eo.verse ?? ei + 1), 30),
        v: sanitizePlainText(eo.v ?? eo.text ?? '', 4000),
      };
    });
    sections = [{ name: 'सम्पूर्णपाठः', entries }];
  }

  return {
    id: sanitizePlainText(String(obj.id ?? fallbackId), 64) || fallbackId,
    title,
    title_en: typeof obj.title_en === 'string' ? sanitizePlainText(obj.title_en, 160) : undefined,
    author,
    genre: (['shastra', 'mahakavya', 'khandakavya', 'gadya', 'nataka', 'stotra', 'itihasa'].includes(String(obj.genre))
      ? String(obj.genre)
      : 'mahakavya') as BookEdition['genre'],
    domain: sanitizePlainText(String(obj.domain ?? 'sahitya-kavya'), 40),
    sections,
  };
}
