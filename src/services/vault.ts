/*
 * Shriradhakrishnasharnam Informatics — Shriradhakrishna Software Ecosystem
 * Copyright (C) 2026 Shriradhakrishnasharnam Informatics
 * Founder: B. R. Shriradhakrishnasharnam
 * SPDX-License-Identifier: AGPL-3.0-or-later
 */

import type {
  BookEdition,
  ExamAttempt,
  MistakeEntry,
  Question,
  ScholarDraft,
  SlideDeck,
  SRSCard,
  UserPreferences,
} from '../types/models';

const DB_NAME = 'shriradhakrishna_pratispardha_vault';
const DB_VERSION = 1;
const PREFS_KEY = 'shriradhakrishna_pratispardha_prefs_v1';
const LEGACY_PREFS_KEY = 'shri_pratispardha_prefs_v1';

const STORES = [
  'meta',
  'prefs',
  'srs',
  'mistakes',
  'attempts',
  'bookmarks',
  'highlights',
  'drafts',
  'slides',
  'books',
  'customQuestions',
  'curriculumProgress',
  'inProgressExam',
] as const;

export type VaultStore = (typeof STORES)[number];

export const DEFAULT_PREFS: UserPreferences = {
  lang: 'hi',
  studyLang: 'sa+hi',
  script: 'devanagari',
  stripVedicAccents: false,
  phoneticScheme: 'itrans',
  theme: 'agni',
  colorMode: 'light',
  iconStyle: 'filled-gradient',
  fontScale: 100,
  track: 'net-73',
  panchangCity: 'varanasi',
  corpusSource: 'auto',
  onboarded: false,
  sprintDaysCompleted: [],
  targetScore: 210,
  byokEnabled: false,
  byokEndpoint: '',
  byokKey: '',
};

let dbPromise: Promise<IDBDatabase> | null = null;

function openDb(): Promise<IDBDatabase> {
  if (dbPromise) return dbPromise;
  dbPromise = new Promise((resolve, reject) => {
    if (typeof indexedDB === 'undefined') {
      reject(new Error('IndexedDB unavailable'));
      return;
    }
    const req = indexedDB.open(DB_NAME, DB_VERSION);
    req.onupgradeneeded = () => {
      const db = req.result;
      for (const name of STORES) {
        if (!db.objectStoreNames.contains(name)) {
          db.createObjectStore(name, { keyPath: 'id' });
        }
      }
    };
    req.onsuccess = () => resolve(req.result);
    req.onerror = () => reject(req.error ?? new Error('Failed to open IndexedDB'));
  });
  return dbPromise;
}

export async function vaultGetAll<T>(store: VaultStore): Promise<T[]> {
  try {
    const db = await openDb();
    return await new Promise((resolve, reject) => {
      const tx = db.transaction(store, 'readonly');
      const req = tx.objectStore(store).getAll();
      req.onsuccess = () => resolve((req.result as T[]) ?? []);
      req.onerror = () => reject(req.error);
    });
  } catch {
    return [];
  }
}

export async function vaultGet<T>(store: VaultStore, id: string): Promise<T | null> {
  try {
    const db = await openDb();
    return await new Promise((resolve, reject) => {
      const tx = db.transaction(store, 'readonly');
      const req = tx.objectStore(store).get(id);
      req.onsuccess = () => resolve((req.result as T) ?? null);
      req.onerror = () => reject(req.error);
    });
  } catch {
    return null;
  }
}

export async function vaultPut<T extends { id: string }>(store: VaultStore, item: T): Promise<void> {
  const db = await openDb();
  await new Promise<void>((resolve, reject) => {
    const tx = db.transaction(store, 'readwrite');
    tx.objectStore(store).put(item);
    tx.oncomplete = () => resolve();
    tx.onerror = () => reject(tx.error);
  });
}

export async function vaultDelete(store: VaultStore, id: string): Promise<void> {
  const db = await openDb();
  await new Promise<void>((resolve, reject) => {
    const tx = db.transaction(store, 'readwrite');
    tx.objectStore(store).delete(id);
    tx.oncomplete = () => resolve();
    tx.onerror = () => reject(tx.error);
  });
}

export async function vaultClear(store: VaultStore): Promise<void> {
  const db = await openDb();
  await new Promise<void>((resolve, reject) => {
    const tx = db.transaction(store, 'readwrite');
    tx.objectStore(store).clear();
    tx.oncomplete = () => resolve();
    tx.onerror = () => reject(tx.error);
  });
}

export function loadPrefs(): UserPreferences {
  try {
    const raw = localStorage.getItem(PREFS_KEY) ?? localStorage.getItem(LEGACY_PREFS_KEY);
    if (!raw) return { ...DEFAULT_PREFS };
    const parsed = JSON.parse(raw) as Partial<UserPreferences>;
    return { ...DEFAULT_PREFS, ...parsed };
  } catch {
    return { ...DEFAULT_PREFS };
  }
}

export function savePrefs(prefs: UserPreferences): void {
  try {
    localStorage.setItem(PREFS_KEY, JSON.stringify(prefs));
  } catch {
    // storage full or private mode
  }
}

export async function purgeLegacyCaches(): Promise<void> {
  if (typeof caches === 'undefined') return;
  try {
    const keys = await caches.keys();
    await Promise.all(
      keys
        .filter((k) => k.startsWith('shri-pratispardha-') || k.startsWith('srk-pratispardha-'))
        .map((k) => caches.delete(k)),
    );
  } catch {
    // ignore
  }
}

export async function estimateVaultQuota(): Promise<{ usage: number; quota: number }> {
  if (typeof navigator === 'undefined' || !navigator.storage?.estimate) {
    return { usage: 0, quota: 0 };
  }
  try {
    const est = await navigator.storage.estimate();
    return { usage: est.usage ?? 0, quota: est.quota ?? 0 };
  } catch {
    return { usage: 0, quota: 0 };
  }
}

export interface FullBackupPayload {
  app: 'shriradhakrishna-pratispardha';
  version: 2;
  exportedAt: string;
  prefs: UserPreferences;
  srs: SRSCard[];
  mistakes: MistakeEntry[];
  attempts: ExamAttempt[];
  bookmarks: Array<{ id: string; kind: string; title: string; ref: string; note?: string; createdAt: number }>;
  drafts: ScholarDraft[];
  slides: SlideDeck[];
  books: BookEdition[];
  customQuestions: Question[];
  curriculumProgress: Array<{ id: string; completed: boolean; score?: number; updatedAt: number }>;
}

export async function exportFullBackup(): Promise<FullBackupPayload> {
  const [srs, mistakes, attempts, bookmarks, drafts, slides, books, customQuestions, curriculumProgress] =
    await Promise.all([
      vaultGetAll<SRSCard>('srs'),
      vaultGetAll<MistakeEntry>('mistakes'),
      vaultGetAll<ExamAttempt>('attempts'),
      vaultGetAll<FullBackupPayload['bookmarks'][number]>('bookmarks'),
      vaultGetAll<ScholarDraft>('drafts'),
      vaultGetAll<SlideDeck>('slides'),
      vaultGetAll<BookEdition>('books'),
      vaultGetAll<Question>('customQuestions'),
      vaultGetAll<FullBackupPayload['curriculumProgress'][number]>('curriculumProgress'),
    ]);

  return {
    app: 'shriradhakrishna-pratispardha',
    version: 2,
    exportedAt: new Date().toISOString(),
    prefs: loadPrefs(),
    srs,
    mistakes,
    attempts,
    bookmarks,
    drafts,
    slides,
    books,
    customQuestions,
    curriculumProgress,
  };
}

export async function importFullBackup(payload: FullBackupPayload): Promise<number> {
  let count = 0;
  if (payload.prefs) {
    savePrefs({ ...DEFAULT_PREFS, ...payload.prefs });
  }
  const putAll = async <T extends { id: string }>(store: VaultStore, rows?: T[]) => {
    if (!Array.isArray(rows)) return;
    for (const row of rows) {
      if (row && typeof row.id === 'string') {
        await vaultPut(store, row);
        count++;
      }
    }
  };
  await putAll('srs', payload.srs);
  await putAll('mistakes', payload.mistakes);
  await putAll('attempts', payload.attempts);
  await putAll('bookmarks', payload.bookmarks);
  await putAll('drafts', payload.drafts);
  await putAll('slides', payload.slides);
  await putAll('books', payload.books);
  await putAll('customQuestions', payload.customQuestions);
  await putAll('curriculumProgress', payload.curriculumProgress);
  return count;
}
