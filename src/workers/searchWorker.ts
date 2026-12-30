/*
 * Shriradhakrishnasharnam Informatics — Shriradhakrishna Software Ecosystem
 * Copyright (C) 2026 Shriradhakrishnasharnam Informatics
 * Founder: B. R. Shriradhakrishnasharnam
 * SPDX-License-Identifier: AGPL-3.0-or-later
 */

import { normalizeSanskrit } from '../utils/sanskrit/normalizeSanskrit';

export interface SearchDoc {
  id: string;
  kind:
    | 'sutra'
    | 'dhatu'
    | 'kosha'
    | 'guide'
    | 'dialogue'
    | 'thesis'
    | 'question'
    | 'book'
    | 'tier'
    | 'monograph'
    | 'tool'
    | 'mnemonic'
    | 'subject-guide'
    | 'cheatsheet';
  title: string;
  subtitle: string;
  route: string;
  refId?: string;
  normText?: string;
}

let index: Array<SearchDoc & { norm: string }> = [];
let seenIds = new Set<string>();

self.onmessage = (
  ev: MessageEvent<{ type: 'build' | 'append' | 'query'; docs?: SearchDoc[]; q?: string; reqId?: number }>,
) => {
  const msg = ev.data;
  if (msg.type === 'build' && Array.isArray(msg.docs)) {
    seenIds = new Set<string>();
    index = [];
    for (const d of msg.docs) {
      if (seenIds.has(d.id)) continue;
      seenIds.add(d.id);
      index.push({
        ...d,
        norm: normalizeSanskrit(`${d.title} ${d.subtitle} ${d.normText ?? ''}`),
      });
    }
    self.postMessage({ type: 'ready', count: index.length });
    return;
  }
  if (msg.type === 'append' && Array.isArray(msg.docs)) {
    let added = 0;
    for (const d of msg.docs) {
      if (seenIds.has(d.id)) continue;
      seenIds.add(d.id);
      index.push({
        ...d,
        norm: normalizeSanskrit(`${d.title} ${d.subtitle} ${d.normText ?? ''}`),
      });
      added += 1;
    }
    self.postMessage({ type: 'appended', added, count: index.length });
    return;
  }
  if (msg.type === 'query') {
    const q = normalizeSanskrit(msg.q ?? '');
    if (!q) {
      self.postMessage({ type: 'results', reqId: msg.reqId, results: index.slice(0, 24) });
      return;
    }
    const rawLower = (msg.q ?? '').toLowerCase().trim();
    const hits: Array<SearchDoc & { score: number }> = [];
    for (const d of index) {
      const titleNorm = normalizeSanskrit(d.title);
      let score = 0;
      if (titleNorm.startsWith(q)) score = 100;
      else if (d.title.toLowerCase().includes(rawLower)) score = 85;
      else if (titleNorm.includes(q)) score = 70;
      else if (d.norm.includes(q)) score = 40;
      if (score > 0) {
        hits.push({ id: d.id, kind: d.kind, title: d.title, subtitle: d.subtitle, route: d.route, refId: d.refId, score });
      }
    }
    hits.sort((a, b) => b.score - a.score);
    self.postMessage({ type: 'results', reqId: msg.reqId, results: hits.slice(0, 40) });
  }
};
