/*
 * Shriradhakrishnasharnam Informatics — Shriradhakrishna Software Ecosystem
 * Copyright (C) 2026 Shriradhakrishnasharnam Informatics
 * Founder: B. R. Shriradhakrishnasharnam
 * SPDX-License-Identifier: AGPL-3.0-or-later
 */

/**
 * Strict text sanitization for user-imported JSON/TXT content (no innerHTML injection).
 */
export function sanitizePlainText(input: unknown, maxLen = 20000): string {
  if (typeof input !== 'string') return '';
  return input
    .normalize('NFC')
    .replace(/<script[\s\S]*?<\/script>/gi, '')
    .replace(/<style[\s\S]*?<\/style>/gi, '')
    .replace(/<[^>]+>/g, '')
    .slice(0, maxLen)
    .trim();
}
