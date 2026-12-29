/*
 * Shriradhakrishnasharnam Informatics — Shriradhakrishna Software Ecosystem
 * Copyright (C) 2026 Shriradhakrishnasharnam Informatics
 * Founder: B. R. Shriradhakrishnasharnam
 * SPDX-License-Identifier: AGPL-3.0-or-later
 */

import type { SRSCard } from '../types/models';

const DAY_MS = 24 * 60 * 60 * 1000;

export function createSRSCard(
  id: string,
  deck: SRSCard['deck'],
  front: string,
  back: string,
  citation?: string,
): SRSCard {
  return {
    id,
    deck,
    front,
    back,
    citation,
    interval: 0,
    repetition: 0,
    ease: 2.5,
    dueAt: Date.now(),
  };
}

/**
 * SuperMemo-2 (SM-2) spaced-repetition update.
 * quality: 0..5 (0-2 = lapse/repeat, 3 = hard, 4 = good, 5 = easy)
 */
export function reviewSM2(card: SRSCard, quality: 0 | 1 | 2 | 3 | 4 | 5, now = Date.now()): SRSCard {
  const q = Math.max(0, Math.min(5, quality));
  let { repetition, interval, ease } = card;

  if (q < 3) {
    repetition = 0;
    interval = 1;
  } else {
    if (repetition === 0) interval = 1;
    else if (repetition === 1) interval = 6;
    else interval = Math.max(1, Math.round(interval * ease));
    repetition += 1;
  }

  ease = ease + (0.1 - (5 - q) * (0.08 + (5 - q) * 0.02));
  if (ease < 1.3) ease = 1.3;

  return {
    ...card,
    repetition,
    interval,
    ease: Number(ease.toFixed(2)),
    dueAt: now + interval * DAY_MS,
    lastQuality: q,
  };
}

export function isCardDue(card: SRSCard, now = Date.now()): boolean {
  return card.dueAt <= now;
}
