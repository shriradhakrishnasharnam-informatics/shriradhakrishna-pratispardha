/*
 * Shriradhakrishnasharnam Informatics — Shriradhakrishna Software Ecosystem
 * Copyright (C) 2026 Shriradhakrishnasharnam Informatics
 * Founder: B. R. Shriradhakrishnasharnam
 * SPDX-License-Identifier: AGPL-3.0-or-later
 */

import type { BookEdition, UserPreferences } from '../types/models';
import { parseJsonToBook } from '../utils/bookParser';
import { vaultDelete, vaultGet, vaultPut } from './vault';

// Primary authoritative corpus & reference repository
export const VANGMAY_JSDELIVR_BASE =
  'https://cdn.jsdelivr.net/gh/shriradhakrishnasharnam-informatics/shriradhakrishna-sanskrit-vangmay@main/';
export const VANGMAY_RAW_BASE =
  'https://raw.githubusercontent.com/shriradhakrishnasharnam-informatics/shriradhakrishna-sanskrit-vangmay/main/';

// Legacy fallback mirror
const LEGACY_JSDELIVR_BASE = 'https://cdn.jsdelivr.net/gh/shriradhakrishnasharnam/sanskrit-sahitya@main/';
const LEGACY_RAW_BASE = 'https://raw.githubusercontent.com/shriradhakrishnasharnam/sanskrit-sahitya/main/';
const LOCAL_DATA_BASE = `${import.meta.env.BASE_URL}data/`;

export interface CatalogBookMeta {
  id: string;
  title: string;
  section: string;
  entry_count: number;
  source_files?: string[];
}

export interface VangmayAssetMeta {
  id: string;
  path: string;
  label: string;
  category: 'ashtadhyayi' | 'chhanda' | 'dhatu' | 'kosha' | 'stotra' | 'text';
  approxBytes: number;
}

export interface DownloadProgress {
  active: boolean;
  done: number;
  total: number;
  currentLabel: string;
  bytesDone: number;
  failed: string[];
}

export const VANGMAY_REFERENCE_FILES: VangmayAssetMeta[] = [
  { id: 'ref_ashtadhyayi', path: 'reference/ashtadhyayi.json', label: 'अष्टाध्यायी सूत्र-कोशः (Aṣṭādhyāyī)', category: 'ashtadhyayi', approxBytes: 286126 },
  { id: 'ref_chhanda', path: 'reference/chhanda.json', label: 'छन्दः-शास्त्रम् (Chhanda)', category: 'chhanda', approxBytes: 120416 },
  { id: 'ref_dhatu', path: 'reference/dhatu.json', label: 'धातुपाठः (Dhātu Treasury)', category: 'dhatu', approxBytes: 339801 },
  { id: 'ref_kosha_amara', path: 'reference/kosha/amara.json', label: 'अमरकोशः (Amarakośa)', category: 'kosha', approxBytes: 5324289 },
  { id: 'ref_kosha_apte0', path: 'reference/kosha/apte0.json', label: 'आपटे-कोशः भाग ० (Apte 0)', category: 'kosha', approxBytes: 1711390 },
  { id: 'ref_kosha_apte1', path: 'reference/kosha/apte1.json', label: 'आपटे-कोशः भाग १ (Apte 1)', category: 'kosha', approxBytes: 5417163 },
  { id: 'ref_kosha_apte2', path: 'reference/kosha/apte2.json', label: 'आपटे-कोशः भाग २ (Apte 2)', category: 'kosha', approxBytes: 5045957 },
  { id: 'ref_kosha_mw0', path: 'reference/kosha/mw0.json', label: 'Monier-Williams 0', category: 'kosha', approxBytes: 9510447 },
  { id: 'ref_kosha_mw1', path: 'reference/kosha/mw1.json', label: 'Monier-Williams 1', category: 'kosha', approxBytes: 6665812 },
  { id: 'ref_kosha_mw2', path: 'reference/kosha/mw2.json', label: 'Monier-Williams 2', category: 'kosha', approxBytes: 6713251 },
  { id: 'ref_kosha_mw3', path: 'reference/kosha/mw3.json', label: 'Monier-Williams 3', category: 'kosha', approxBytes: 6886143 },
  { id: 'ref_kosha_mw4', path: 'reference/kosha/mw4.json', label: 'Monier-Williams 4', category: 'kosha', approxBytes: 6956047 },
  { id: 'ref_kosha_mw5', path: 'reference/kosha/mw5.json', label: 'Monier-Williams 5', category: 'kosha', approxBytes: 5547174 },
];

export const VANGMAY_STOTRA_FILES: VangmayAssetMeta[] = [
  { id: 'stotra_part1', path: 'adhyatma-shastra/shriradhakrishna-stotra-sangrah-part1.json', label: 'श्रीराधाकृष्ण स्तोत्र-संग्रह भाग १', category: 'stotra', approxBytes: 23149129 },
  { id: 'stotra_part2', path: 'adhyatma-shastra/shriradhakrishna-stotra-sangrah-part2.json', label: 'श्रीराधाकृष्ण स्तोत्र-संग्रह भाग २', category: 'stotra', approxBytes: 22281489 },
];

export const VANGMAY_TEXT_FILES: VangmayAssetMeta[] = [
  { id: 'vr_1', path: 'texts/valmiki-ramayana/1-BalaKandam-mulam.txt', label: 'वाल्मीकिरामायणम् — बालकाण्डम्', category: 'text', approxBytes: 558743 },
  { id: 'vr_2', path: 'texts/valmiki-ramayana/2-AyodhyaKandam-mulam.txt', label: 'वाल्मीकिरामायणम् — अयोध्याकाण्डम्', category: 'text', approxBytes: 1065447 },
  { id: 'vr_3', path: 'texts/valmiki-ramayana/3-AranyaKandam-mulam.txt', label: 'वाल्मीकिरामायणम् — अरण्यकाण्डम्', category: 'text', approxBytes: 609455 },
  { id: 'vr_4', path: 'texts/valmiki-ramayana/4-KishkindhaKandam-mulam.txt', label: 'वाल्मीकिरामायणम् — किष्किन्धाकाण्डम्', category: 'text', approxBytes: 618405 },
  { id: 'vr_5', path: 'texts/valmiki-ramayana/5-SundaraKandam-mulam.txt', label: 'वाल्मीकिरामायणम् — सुन्दरकाण्डम्', category: 'text', approxBytes: 715475 },
  { id: 'vr_6', path: 'texts/valmiki-ramayana/6-YuddhaKandam-mulam.txt', label: 'वाल्मीकिरामायणम् — युद्धकाण्डम्', category: 'text', approxBytes: 1441497 },
  { id: 'vr_7', path: 'texts/valmiki-ramayana/7-UttaraKandam-mulam.txt', label: 'वाल्मीकिरामायणम् — उत्तरकाण्डम्', category: 'text', approxBytes: 873730 },
];

export async function fetchLocalPack<T>(filename: string): Promise<T> {
  const res = await fetch(`${LOCAL_DATA_BASE}${filename}`);
  if (!res.ok) throw new Error(`Failed to load ${filename}: HTTP ${res.status}`);
  return (await res.json()) as T;
}

function buildUrls(relPath: string, source: UserPreferences['corpusSource']): string[] {
  if (source === 'local') return [`${LOCAL_DATA_BASE}corpus/${relPath}`];
  if (source === 'jsdelivr') return [`${VANGMAY_JSDELIVR_BASE}${relPath}`, `${LEGACY_JSDELIVR_BASE}${relPath}`];
  if (source === 'raw') return [`${VANGMAY_RAW_BASE}${relPath}`, `${LEGACY_RAW_BASE}${relPath}`];
  return [
    `${LOCAL_DATA_BASE}corpus/${relPath}`,
    `${VANGMAY_JSDELIVR_BASE}${relPath}`,
    `${VANGMAY_RAW_BASE}${relPath}`,
    `${LEGACY_JSDELIVR_BASE}${relPath}`,
    `${LEGACY_RAW_BASE}${relPath}`,
  ];
}

async function fetchJsonWithFallback(relPath: string, source: UserPreferences['corpusSource']): Promise<unknown> {
  if (source === 'offline') throw new Error('Offline Cache Only mode is active.');
  const urls = buildUrls(relPath, source);
  let lastErr: unknown = new Error('No source available');
  for (const url of urls) {
    try {
      const controller = new AbortController();
      const t = setTimeout(() => controller.abort(), 15000);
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

async function fetchTextWithFallback(relPath: string, source: UserPreferences['corpusSource']): Promise<string> {
  if (source === 'offline') throw new Error('Offline Cache Only mode is active.');
  const urls = buildUrls(relPath, source);
  let lastErr: unknown = new Error('No source available');
  for (const url of urls) {
    try {
      const res = await fetch(url);
      if (res.ok) return await res.text();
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
      await vaultPut('meta', { id: 'corpus_catalog', books, source: 'shriradhakrishna-sanskrit-vangmay', updatedAt: Date.now() });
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

// Generic adaptive reference loader cached inside IndexedDB meta store
export async function loadReferenceAsset<T = unknown>(
  asset: VangmayAssetMeta,
  source: UserPreferences['corpusSource'],
): Promise<T | null> {
  const cached = await vaultGet<{ id: string; data: T }>('meta', asset.id);
  if (cached?.data !== undefined) return cached.data;
  if (source === 'offline') return null;
  try {
    const raw = asset.path.endsWith('.txt')
      ? ((await fetchTextWithFallback(asset.path, source)) as unknown as T)
      : ((await fetchJsonWithFallback(asset.path, source)) as T);
    await vaultPut('meta', { id: asset.id, path: asset.path, label: asset.label, data: raw, updatedAt: Date.now() });
    return raw;
  } catch {
    return null;
  }
}

export async function loadRemoteAshtadhyayi(source: UserPreferences['corpusSource']): Promise<Record<string, string> | null> {
  const cached = await vaultGet<{ id: string; data: Record<string, string> }>('meta', 'remote_ashtadhyayi');
  if (cached?.data) return cached.data;
  const refAsset = VANGMAY_REFERENCE_FILES[0];
  const raw = await loadReferenceAsset<{ data?: Record<string, string> }>(refAsset, source);
  if (raw?.data && typeof raw.data === 'object') {
    await vaultPut('meta', { id: 'remote_ashtadhyayi', data: raw.data, updatedAt: Date.now() });
    return raw.data;
  }
  return null;
}

export async function loadRemoteChhanda(source: UserPreferences['corpusSource']): Promise<unknown[] | null> {
  const asset = VANGMAY_REFERENCE_FILES.find((a) => a.id === 'ref_chhanda');
  if (!asset) return null;
  const raw = await loadReferenceAsset<{ data?: unknown[] }>(asset, source);
  return Array.isArray(raw?.data) ? raw.data : null;
}

export async function loadRemoteDhatu(source: UserPreferences['corpusSource']): Promise<unknown[] | null> {
  const asset = VANGMAY_REFERENCE_FILES.find((a) => a.id === 'ref_dhatu');
  if (!asset) return null;
  const raw = await loadReferenceAsset<{ data?: unknown[] }>(asset, source);
  return Array.isArray(raw?.data) ? raw.data : null;
}

export async function getCachedAssetIds(): Promise<Set<string>> {
  const all = [...VANGMAY_REFERENCE_FILES, ...VANGMAY_STOTRA_FILES, ...VANGMAY_TEXT_FILES];
  const out = new Set<string>();
  for (const a of all) {
    const rec = await vaultGet<{ id: string }>('meta', a.id);
    if (rec) out.add(a.id);
  }
  return out;
}

// Concurrency-controlled batch downloader (default concurrency 4)
async function downloadAssetsBatch(
  assets: VangmayAssetMeta[],
  source: UserPreferences['corpusSource'],
  onProgress?: (p: DownloadProgress) => void,
  concurrency = 4,
): Promise<DownloadProgress> {
  const progress: DownloadProgress = { active: true, done: 0, total: assets.length, currentLabel: '', bytesDone: 0, failed: [] };
  let idx = 0;
  async function worker() {
    while (idx < assets.length) {
      const item = assets[idx++];
      progress.currentLabel = item.label;
      onProgress?.({ ...progress });
      const res = await loadReferenceAsset(item, source);
      if (res !== null) progress.bytesDone += item.approxBytes;
      else progress.failed.push(item.id);
      progress.done += 1;
      onProgress?.({ ...progress });
    }
  }
  await Promise.all(Array.from({ length: Math.min(concurrency, assets.length) }, () => worker()));
  progress.active = false;
  progress.currentLabel = progress.failed.length ? `Done (${progress.failed.length} failed)` : 'Complete — Offline Ready';
  onProgress?.({ ...progress });
  return progress;
}

export async function downloadReferenceOnly(
  source: UserPreferences['corpusSource'],
  onProgress?: (p: DownloadProgress) => void,
): Promise<DownloadProgress> {
  return downloadAssetsBatch(VANGMAY_REFERENCE_FILES, source, onProgress, 4);
}

export async function downloadStotraSangrah(
  source: UserPreferences['corpusSource'],
  onProgress?: (p: DownloadProgress) => void,
): Promise<DownloadProgress> {
  return downloadAssetsBatch(VANGMAY_STOTRA_FILES, source, onProgress, 2);
}

export async function downloadAllVangmay(
  source: UserPreferences['corpusSource'],
  onProgress?: (p: DownloadProgress) => void,
): Promise<DownloadProgress> {
  const catalog = await loadRemoteCatalog(source);
  const allAssets = [...VANGMAY_REFERENCE_FILES, ...VANGMAY_STOTRA_FILES, ...VANGMAY_TEXT_FILES];
  const total = allAssets.length + catalog.length;
  const progress: DownloadProgress = { active: true, done: 0, total, currentLabel: 'Preparing…', bytesDone: 0, failed: [] };
  await downloadAssetsBatch(allAssets, source, (p) => {
    progress.done = p.done;
    progress.bytesDone = p.bytesDone;
    progress.currentLabel = p.currentLabel;
    progress.failed = [...p.failed];
    onProgress?.({ ...progress });
  }, 4);
  // Download all 97 books in parallel batches of 4
  let bIdx = 0;
  async function bookWorker() {
    while (bIdx < catalog.length) {
      const meta = catalog[bIdx++];
      progress.currentLabel = meta.title;
      onProgress?.({ ...progress });
      try {
        await loadRemoteBook(meta, source);
      } catch {
        progress.failed.push(meta.id);
      }
      progress.done += 1;
      onProgress?.({ ...progress });
    }
  }
  await Promise.all(Array.from({ length: 4 }, () => bookWorker()));
  progress.active = false;
  progress.currentLabel = progress.failed.length ? `Finished (${progress.failed.length} failed)` : 'All Vangmay & Reference files cached offline';
  onProgress?.({ ...progress });
  return progress;
}
