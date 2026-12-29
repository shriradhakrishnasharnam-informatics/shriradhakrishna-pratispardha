/*
 * Shriradhakrishnasharnam Informatics — Shriradhakrishna Software Ecosystem
 * Copyright (C) 2026 Shriradhakrishnasharnam Informatics
 * Founder: B. R. Shriradhakrishnasharnam
 * SPDX-License-Identifier: AGPL-3.0-or-later
 */

import type { Lang } from '../types/models';
import { en, type Dict, type DictKey } from './en';
import { hi } from './hi';
import { sa } from './sa';

export type { Dict, DictKey };

const DICTS: Record<Lang, Dict> = { en, hi, sa };

export function t(lang: Lang, key: DictKey): string {
  return DICTS[lang]?.[key] ?? en[key] ?? key;
}

export function pickLang<T extends string>(lang: Lang, map: { sa: T; hi: T; en: T }): T {
  return map[lang] ?? map.en;
}
