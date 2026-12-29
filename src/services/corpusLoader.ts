/*
 * Shriradhakrishnasharnam Informatics — Shriradhakrishna Software Ecosystem
 * Copyright (C) 2026 Shriradhakrishnasharnam Informatics
 * Founder: B. R. Shriradhakrishnasharnam
 * SPDX-License-Identifier: AGPL-3.0-or-later
 */

import type { BookEdition, UserPreferences } from '../types/models';
import { parseJsonToBook } from '../utils/bookParser';
import { vaultDelete, vaultGet, vaultPut } from './vault';

const JSDELIVR_BASE = 'https://cdn.jsdelivr.net/gh/shriradhakrishnasharnam/sanskrit-sahitya@main/';
const RAW_BASE = 'https://raw.githubusercontent.com/shriradhakrishnasharnam/sanskrit-sahitya/main/';
const LOCAL_DATA_BASE = `${import.meta.env.BASE_URL}data/`;

export interface CatalogBookMeta {
  id: string;
  title: string;
  section: string;
  entry_count: number;
  source_files?: string[];
}

export async function fetchLocalPack<T>(filename: string): Promise<T> {
  const res = await fetch(`${LOCAL_DATA_BASE}${filename}`);
  if (!res.ok) throw new Error(`Failed to load ${filename}: HTTP ${res.status}`);
  return (await res.json()) as T;
}

async function fetchJsonWithFallback(relPath: string, source: UserPreferences['corpusSource']): Promise<unknown> {
  if (source === 'offline') throw new Error('Offline Cache Only mode is active.');
  const urls: string[] = [];
  if (source === 'local') urls.push(`${LOCAL_DATA_BASE}corpus/${relPath}`);
  else if (source === 'jsdelivr') urls.push(`${JSDELIVR_BASE}${relPath}`);
  else if (source === 'raw') urls.push(`${RAW_BASE}${relPath}`);
  else {
    urls.push(`${LOCAL_DATA_BASE}corpus/${relPath}`, `${JSDELIVR_BASE}${relPath}`, `${RAW_BASE}${relPath}`);
  }

  let lastErr: unknown = new Error('No source available');
  for (const url of urls) {
    try {
      const controller = new AbortController();
      const t = setTimeout(() => controller.abort(), 8000);
      const res = await fetch(url, { signal: controller.signal });
      clearTimeout(t);
      if (res.ok) return await res.json();
      lastErr = new Error(`HTTP ${res.status} from ${url}`);
    } catch (e) {
      lastErr = e;
    }
  }
  throw lastErr;
}

export async function loadRemoteCatalog(source: UserPreferences['corpusSource']): Promise<CatalogBookMeta[]> {
  const cached = await vaultGet<{ id: string; books: CatalogBookMeta[] }>('meta', 'corpus_catalog');
  if (source === 'offline') return cached?.books ?? [];
  try {
    const raw = (await fetchJsonWithFallback('combined/catalog_index.json', source)) as { books?: CatalogBookMeta[] };
    const books = Array.isArray(raw?.books) ? raw.books : [];
    if (books.length) {
      await vaultPut('meta', { id: 'corpus_catalog', books, updatedAt: Date.now() });
    }
    return books;
  } catch {
    return cached?.books ?? [];
  }
}

export async function loadRemoteBook(
  meta: CatalogBookMeta,
  source: UserPreferences['corpusSource'],
): Promise<BookEdition> {
  const cached = await vaultGet<BookEdition>('books', meta.id);
  if (cached) return cached;
  const raw = await fetchJsonWithFallback(`books/${meta.id}.json`, source);
  const edition = parseJsonToBook(raw, meta.id, meta.title);
  await vaultPut('books', edition);
  return edition;
}

export async function removeCachedBook(bookId: string): Promise<void> {
  await vaultDelete('books', bookId);
}

export async function loadRemoteAshtadhyayi(source: UserPreferences['corpusSource']): Promise<Record<string, string> | null> {
  const cached = await vaultGet<{ id: string; data: Record<string, string> }>('meta', 'remote_ashtadhyayi');
  if (cached?.data) return cached.data;
  if (source === 'offline') return null;
  try {
    const raw = (await fetchJsonWithFallback('reference/ashtadhyayi.json', source)) as { data?: Record<string, string> };
    if (raw?.data && typeof raw.data === 'object') {
      await vaultPut('meta', { id: 'remote_ashtadhyayi', data: raw.data, updatedAt: Date.now() });
      return raw.data;
    }
  } catch {
    // graceful offline fallback
  }
  return null;
}
