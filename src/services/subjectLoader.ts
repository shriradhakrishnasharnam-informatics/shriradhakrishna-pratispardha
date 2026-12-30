/*
 * Shriradhakrishnasharnam Informatics — Shriradhakrishna Software Ecosystem
 * Copyright (C) 2026 Shriradhakrishnasharnam Informatics
 * Founder: B. R. Shriradhakrishnasharnam
 * SPDX-License-Identifier: AGPL-3.0-or-later
 */

import type {
  Question,
  SubjectCheatSheet,
  SubjectId,
  SubjectManifest,
  SubjectMnemonic,
  SubjectStudyGuide,
} from '../types/models';

const SUBJECTS_DB_NAME = 'SRK_Pratispardha_Subjects_DB';
const SUBJECTS_DB_VERSION = 2;
const STORES = ['manifests', 'units', 'studyGuides', 'mnemonics', 'cheatsheets', 'meta'] as const;
type SubjectsStore = (typeof STORES)[number];

const DATA_ROOT = `${import.meta.env.BASE_URL}data/subjects/`;

export const SUBJECT_IDS: SubjectId[] = ['physics', 'botany', 'computer-science'];

export interface SubjectDownloadProgress {
  subject: SubjectId;
  active: boolean;
  done: number;
  total: number;
  bytesDone: number;
  totalBytes: number;
  currentLabel: string;
  failed: string[];
}

interface StoredRecord<T> {
  id: string;
  subject: SubjectId;
  bytes: number;
  updatedAt: number;
  data: T;
}

let dbPromise: Promise<IDBDatabase> | null = null;

function openSubjectsDb(): Promise<IDBDatabase> {
  if (dbPromise) return dbPromise;
  dbPromise = new Promise((resolve, reject) => {
    if (typeof indexedDB === 'undefined') {
      reject(new Error('IndexedDB unavailable'));
      return;
    }
    const req = indexedDB.open(SUBJECTS_DB_NAME, SUBJECTS_DB_VERSION);
    req.onupgradeneeded = (ev) => {
      const db = req.result;
      const tx = req.transaction;
      for (const name of STORES) {
        if (!db.objectStoreNames.contains(name)) {
          db.createObjectStore(name, { keyPath: 'id' });
        } else if (ev.oldVersion > 0 && ev.oldVersion < 2 && tx) {
          // Refresh cached v1 English-only science shards to trilingual v2 packs
          tx.objectStore(name).clear();
        }
      }
    };
    req.onsuccess = () => resolve(req.result);
    req.onerror = () => reject(req.error ?? new Error('Failed to open subjects IndexedDB'));
  });
  return dbPromise;
}

async function idbGet<T>(store: SubjectsStore, id: string): Promise<StoredRecord<T> | null> {
  try {
    const db = await openSubjectsDb();
    return await new Promise((resolve, reject) => {
      const tx = db.transaction(store, 'readonly');
      const req = tx.objectStore(store).get(id);
      req.onsuccess = () => resolve((req.result as StoredRecord<T>) ?? null);
      req.onerror = () => reject(req.error);
    });
  } catch {
    return null;
  }
}

async function idbPut<T>(store: SubjectsStore, rec: StoredRecord<T>): Promise<void> {
  try {
    const db = await openSubjectsDb();
    await new Promise<void>((resolve, reject) => {
      const tx = db.transaction(store, 'readwrite');
      tx.objectStore(store).put(rec);
      tx.oncomplete = () => resolve();
      tx.onerror = () => reject(tx.error);
    });
  } catch {
    // ignore storage quota errors in restricted environments
  }
}

async function idbDelete(store: SubjectsStore, id: string): Promise<void> {
  try {
    const db = await openSubjectsDb();
    await new Promise<void>((resolve, reject) => {
      const tx = db.transaction(store, 'readwrite');
      tx.objectStore(store).delete(id);
      tx.oncomplete = () => resolve();
      tx.onerror = () => reject(tx.error);
    });
  } catch {
    // ignore
  }
}

async function idbGetAllKeys(store: SubjectsStore): Promise<string[]> {
  try {
    const db = await openSubjectsDb();
    return await new Promise((resolve, reject) => {
      const tx = db.transaction(store, 'readonly');
      const req = tx.objectStore(store).getAllKeys();
      req.onsuccess = () => resolve(((req.result as IDBValidKey[]) ?? []).map(String));
      req.onerror = () => reject(req.error);
    });
  } catch {
    return [];
  }
}

async function fetchJsonWithSize<T>(relPath: string): Promise<{ data: T; bytes: number }> {
  const res = await fetch(`${DATA_ROOT}${relPath}`);
  if (!res.ok) throw new Error(`Failed to fetch ${relPath}: HTTP ${res.status}`);
  const text = await res.text();
  return {
    data: JSON.parse(text) as T,
    bytes: new TextEncoder().encode(text).length,
  };
}

export async function loadSubjectManifest(subject: SubjectId, forceRefresh = false): Promise<SubjectManifest> {
  const id = `manifest:${subject}`;
  if (!forceRefresh) {
    const cached = await idbGet<SubjectManifest>('manifests', id);
    if (cached?.data) return cached.data;
  }
  const { data, bytes } = await fetchJsonWithSize<SubjectManifest>(`${subject}/manifest.json`);
  await idbPut('manifests', { id, subject, bytes, updatedAt: Date.now(), data });
  return data;
}

export async function loadSubjectUnit(subject: SubjectId, unitFile: string): Promise<Question[]> {
  const key = `unit:${subject}:${unitFile}`;
  const cached = await idbGet<{ questions: Question[] }>('units', key);
  if (cached?.data?.questions) return cached.data.questions;
  const { data, bytes } = await fetchJsonWithSize<{ questions: Question[] }>(`${subject}/${unitFile}`);
  await idbPut('units', { id: key, subject, bytes, updatedAt: Date.now(), data });
  return data.questions ?? [];
}

export async function removeCachedSubjectUnit(subject: SubjectId, unitFile: string): Promise<void> {
  await idbDelete('units', `unit:${subject}:${unitFile}`);
}

export async function loadSubjectStudyGuides(subject: SubjectId): Promise<SubjectStudyGuide[]> {
  const key = `guides:${subject}`;
  const cached = await idbGet<{ guides: SubjectStudyGuide[] }>('studyGuides', key);
  if (cached?.data?.guides) return cached.data.guides;
  const { data, bytes } = await fetchJsonWithSize<{ guides: SubjectStudyGuide[] }>(`${subject}/study-guides.json`);
  await idbPut('studyGuides', { id: key, subject, bytes, updatedAt: Date.now(), data });
  return data.guides ?? [];
}

export async function loadSubjectMnemonics(subject: SubjectId): Promise<SubjectMnemonic[]> {
  const key = `mnemonics:${subject}`;
  const cached = await idbGet<{ mnemonics: SubjectMnemonic[] }>('mnemonics', key);
  if (cached?.data?.mnemonics) return cached.data.mnemonics;
  const { data, bytes } = await fetchJsonWithSize<{ mnemonics: SubjectMnemonic[] }>(`${subject}/mnemonics.json`);
  await idbPut('mnemonics', { id: key, subject, bytes, updatedAt: Date.now(), data });
  return data.mnemonics ?? [];
}

export async function loadSubjectCheatsheets(subject: SubjectId): Promise<SubjectCheatSheet[]> {
  const key = `cheatsheets:${subject}`;
  const cached = await idbGet<{ cheatsheets: SubjectCheatSheet[] }>('cheatsheets', key);
  if (cached?.data?.cheatsheets) return cached.data.cheatsheets;
  const { data, bytes } = await fetchJsonWithSize<{ cheatsheets: SubjectCheatSheet[] }>(`${subject}/cheatsheets.json`);
  await idbPut('cheatsheets', { id: key, subject, bytes, updatedAt: Date.now(), data });
  return data.cheatsheets ?? [];
}

export async function getCachedUnitFiles(subject: SubjectId): Promise<Set<string>> {
  const keys = await idbGetAllKeys('units');
  const prefix = `unit:${subject}:`;
  return new Set(keys.filter((k) => k.startsWith(prefix)).map((k) => k.slice(prefix.length)));
}

export async function loadAllCachedQuestionsForSubject(subject: SubjectId): Promise<Question[]> {
  const files = await getCachedUnitFiles(subject);
  const out: Question[] = [];
  for (const f of Array.from(files).sort()) {
    const rec = await idbGet<{ questions: Question[] }>('units', `unit:${subject}:${f}`);
    if (rec?.data?.questions) out.push(...rec.data.questions);
  }
  return out;
}

export async function loadAllQuestionsForSubject(
  subject: SubjectId,
  onUnitLoaded?: (questions: Question[], unitTitle: string) => void,
): Promise<Question[]> {
  const manifest = await loadSubjectManifest(subject);
  const all: Question[] = [];
  for (const u of manifest.units) {
    const qs = await loadSubjectUnit(subject, u.file);
    all.push(...qs);
    onUnitLoaded?.(qs, u.title_en);
  }
  return all;
}

export async function downloadFullSubjectPack(
  subject: SubjectId,
  onProgress?: (p: SubjectDownloadProgress) => void,
): Promise<SubjectDownloadProgress> {
  const manifest = await loadSubjectManifest(subject, true);
  const items: Array<{ label: string; bytes: number; run: () => Promise<unknown> }> = [
    ...manifest.units.map((u) => ({
      label: `${u.code}: ${u.title_en}`,
      bytes: u.bytes,
      run: () => loadSubjectUnit(subject, u.file),
    })),
    { label: 'Study Guides', bytes: manifest.study_guides_bytes ?? 0, run: () => loadSubjectStudyGuides(subject) },
    { label: 'Mnemonics Vault', bytes: manifest.mnemonics_bytes ?? 0, run: () => loadSubjectMnemonics(subject) },
    { label: 'A4 Print Cheat Sheets', bytes: manifest.cheatsheets_bytes ?? 0, run: () => loadSubjectCheatsheets(subject) },
  ];

  const totalBytes = items.reduce((s, it) => s + it.bytes, 0);
  const progress: SubjectDownloadProgress = {
    subject,
    active: true,
    done: 0,
    total: items.length,
    bytesDone: 0,
    totalBytes,
    currentLabel: 'Preparing…',
    failed: [],
  };
  onProgress?.({ ...progress });

  let idx = 0;
  const worker = async () => {
    while (idx < items.length) {
      const cur = items[idx++];
      progress.currentLabel = cur.label;
      onProgress?.({ ...progress });
      try {
        await cur.run();
        progress.bytesDone += cur.bytes;
      } catch {
        progress.failed.push(cur.label);
      }
      progress.done += 1;
      onProgress?.({ ...progress });
    }
  };
  await Promise.all([worker(), worker(), worker()]);

  progress.active = false;
  progress.currentLabel = progress.failed.length
    ? `Done with ${progress.failed.length} error(s)`
    : 'Offline Ready';
  onProgress?.({ ...progress });
  return progress;
}

export async function removeFullSubjectPack(subject: SubjectId): Promise<void> {
  const cachedUnits = await getCachedUnitFiles(subject);
  for (const f of cachedUnits) {
    await idbDelete('units', `unit:${subject}:${f}`);
  }
  await Promise.all([
    idbDelete('studyGuides', `guides:${subject}`),
    idbDelete('mnemonics', `mnemonics:${subject}`),
    idbDelete('cheatsheets', `cheatsheets:${subject}`),
  ]);
}

export function formatMB(bytes: number): string {
  if (bytes <= 0) return '0.0 MB';
  return `${(bytes / (1024 * 1024)).toFixed(2)} MB`;
}
