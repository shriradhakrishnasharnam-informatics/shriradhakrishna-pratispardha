/*
 * Shriradhakrishnasharnam Informatics — Shriradhakrishna Software Ecosystem
 * Copyright (C) 2026 Shriradhakrishnasharnam Informatics
 * Founder: B. R. Shriradhakrishnasharnam
 * SPDX-License-Identifier: AGPL-3.0-or-later
 */

import type { Question } from '../types/models';
import type { PyqIndex, PyqPaper, PyqSectionPack } from '../types/pyq';

const PYQ_CACHE = 'shriradhakrishna-pratispardha-pyq-v1';
const memSections = new Map<string, PyqSectionPack>();
let memIndex: PyqIndex | null = null;

function pyqUrl(filename: string): string {
  return `${import.meta.env.BASE_URL}data/pyq/${filename}`;
}

async function fetchCachedJson<T>(filename: string): Promise<T> {
  const url = pyqUrl(filename);
  if (typeof caches !== 'undefined') {
    try {
      const cache = await caches.open(PYQ_CACHE);
      const hit = await cache.match(url);
      if (hit) {
        return (await hit.json()) as T;
      }
      const res = await fetch(url);
      if (!res.ok) throw new Error(`HTTP ${res.status} for ${filename}`);
      await cache.put(url, res.clone());
      return (await res.json()) as T;
    } catch {
      // Fallback to direct fetch if CacheStorage is restricted
    }
  }
  const res = await fetch(url);
  if (!res.ok) throw new Error(`HTTP ${res.status} for ${filename}`);
  return (await res.json()) as T;
}

export async function loadPyqIndex(): Promise<PyqIndex> {
  if (memIndex) return memIndex;
  memIndex = await fetchCachedJson<PyqIndex>('index.json');
  return memIndex;
}

export async function loadPyqSection(file: string): Promise<PyqSectionPack> {
  const existing = memSections.get(file);
  if (existing) return existing;
  const pack = await fetchCachedJson<PyqSectionPack>(file);
  memSections.set(file, pack);
  return pack;
}

export async function getCachedPyqFiles(): Promise<Set<string>> {
  const out = new Set<string>();
  if (typeof caches === 'undefined') return out;
  try {
    const cache = await caches.open(PYQ_CACHE);
    const keys = await cache.keys();
    for (const req of keys) {
      const name = req.url.split('/').pop()?.split('?')[0];
      if (name && name.startsWith('sec-') && name.endsWith('.json')) {
        out.add(name);
      }
    }
  } catch {
    // ignore
  }
  return out;
}

export async function cacheAllPyqSections(
  index: PyqIndex,
  onProgress?: (done: number, total: number, currentTitle: string) => void,
): Promise<number> {
  let done = 0;
  for (const sec of index.sections) {
    onProgress?.(done, index.sections.length, sec.title_en);
    await loadPyqSection(sec.file);
    done += 1;
    onProgress?.(done, index.sections.length, sec.title_en);
  }
  return done;
}

/** Converts an objective PYQ paper into CBT Exam Arena Question[] format. */
export function pyqPaperToQuestions(paper: PyqPaper, sectionTitle: string): Question[] {
  const qs = paper.questions ?? [];
  const labelToIdx: Record<string, number> = { A: 0, B: 1, C: 2, D: 3, E: 4 };
  const track: Question['track'] =
    paper.section === 1
      ? ['phd']
      : paper.section === 4
        ? ['net-73', 'net-25']
        : paper.section === 2 || paper.section === 9
          ? ['ap-sanskrit']
          : paper.section === 6 || paper.section === 7
            ? ['tgt-pgt']
            : ['upsc-opt'];

  return qs
    .filter((q) => q.options && q.options.length >= 2 && q.answer && q.answer in labelToIdx)
    .map((q) => {
      const correctIdx = Math.min(q.options.length - 1, labelToIdx[q.answer!] ?? 0);
      const passageText = q.passageId ? paper.passages?.[q.passageId] : undefined;
      return {
        id: `${paper.id}-q${q.num}`,
        track,
        domain: `PYQ ${paper.code}`,
        unit: q.part,
        difficulty: paper.section === 3 || paper.section === 8 || paper.section === 9 ? 3 : 2,
        type: 'mcq',
        stem: q.stem,
        passage_text: passageText,
        options: q.options.map((o) => o.text),
        correct_index: correctIdx,
        explanation: q.explanation ?? 'See official answer key.',
        other_options: q.otherOptions,
        mnemonic: q.mnemonic,
        key_flag: q.keyFlag,
        exam_trap_note: q.keyFlag ? 'Flagged for official answer-key discrepancy / caveat.' : q.mnemonic,
        citation: {
          work_title: paper.title,
          locus: `${sectionTitle} · Q.${q.num}`,
        },
        source_kind: 'community_verified',
        license: 'original-shriradhakrishna-agplv3',
      };
    });
}
