/*
 * Shriradhakrishnasharnam Informatics — Shriradhakrishna Software Ecosystem
 * Copyright (C) 2026 Shriradhakrishnasharnam Informatics
 * Founder: B. R. Shriradhakrishnasharnam
 * SPDX-License-Identifier: AGPL-3.0-or-later
 */

import type { ExamAttempt, Question } from '../types/models';

export interface ScoreOptions {
  marksPerCorrect?: number;
  negativeMark?: number; // e.g. 0, 0.25, 0.33, 0.5
  title?: string;
  preset?: string;
  timeSec?: number;
}

export function scoreExam(
  questions: Question[],
  answers: Record<string, number>,
  opts: ScoreOptions = {},
): ExamAttempt {
  const marksPerCorrect = opts.marksPerCorrect ?? 2;
  const negMark = opts.negativeMark ?? 0;

  let answered = 0;
  let correct = 0;
  let wrong = 0;
  const wrongIds: string[] = [];
  const byDomain: Record<string, { total: number; correct: number }> = {};

  for (const q of questions) {
    if (!byDomain[q.domain]) byDomain[q.domain] = { total: 0, correct: 0 };
    byDomain[q.domain].total += 1;

    const sel = answers[q.id];
    if (sel === undefined || sel === null || sel < 0) continue;
    answered += 1;
    if (sel === q.correct_index) {
      correct += 1;
      byDomain[q.domain].correct += 1;
    } else {
      wrong += 1;
      wrongIds.push(q.id);
    }
  }

  const maxScore = questions.length * marksPerCorrect;
  const rawScore = correct * marksPerCorrect - wrong * negMark * marksPerCorrect;
  const score = Number(rawScore.toFixed(2));

  return {
    id: `attempt-${Date.now().toString(36)}-${Math.random().toString(36).slice(2, 6)}`,
    title: opts.title ?? 'Practice CBT',
    preset: opts.preset ?? 'custom',
    total: questions.length,
    answered,
    correct,
    wrong,
    score,
    maxScore,
    negMark,
    timeSec: opts.timeSec ?? 0,
    timestamp: Date.now(),
    byDomain,
    wrongIds,
  };
}
