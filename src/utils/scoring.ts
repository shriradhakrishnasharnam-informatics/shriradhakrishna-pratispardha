/*
 * Shriradhakrishnasharnam Informatics — Shriradhakrishna Software Ecosystem
 * Copyright (C) 2026 Shriradhakrishnasharnam Informatics
 * Founder: B. R. Shriradhakrishnasharnam
 * SPDX-License-Identifier: AGPL-3.0-or-later
 */

import type { ExamAttempt, ExamSectionBlueprint, Question } from '../types/models';

export interface ScoreOptions {
  marksPerCorrect?: number;
  negativeMark?: number; // fraction of marksPerCorrect, e.g. 0, 0.25, 0.33, 0.5
  title?: string;
  preset?: string;
  timeSec?: number;
}

export interface SectionScoreBreakdown {
  section: string;
  totalQuestions: number;
  maxAttempt: number;
  attempted: number;
  evaluated: number;
  ignoredOverCap: number;
  correct: number;
  wrong: number;
  score: number;
  maxScore: number;
  marksPerCorrect: number;
  negativePenalty: number;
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

/**
 * Authentic CSIR-UGC NET / UGC NET sectioned scoring with exact per-part attempt caps.
 * Just like NTA CBT exams, when a candidate selects more than `maxAttempt` items
 * within a section, only the first `maxAttempt` answered items (in question order)
 * are evaluated toward the score.
 */
export function scoreSectionedExam(
  sectionedQuestions: Array<{ blueprint: ExamSectionBlueprint; questions: Question[] }>,
  answers: Record<string, number>,
  opts: { title: string; preset: string; timeSec: number; applyNegative?: boolean },
): ExamAttempt & { sections: SectionScoreBreakdown[] } {
  const applyNegative = opts.applyNegative ?? true;
  let totalQuestions = 0;
  let totalAnswered = 0;
  let totalCorrect = 0;
  let totalWrong = 0;
  let totalScore = 0;
  let totalMaxScore = 0;
  const wrongIds: string[] = [];
  const byDomain: Record<string, { total: number; correct: number }> = {};
  const sections: SectionScoreBreakdown[] = [];

  for (const { blueprint, questions } of sectionedQuestions) {
    totalQuestions += questions.length;
    const maxAttempt = Math.min(blueprint.maxAttempt, questions.length);
    const negPenalty = applyNegative ? blueprint.negativePenalty : 0;

    let attempted = 0;
    let evaluated = 0;
    let secCorrect = 0;
    let secWrong = 0;

    for (const q of questions) {
      if (!byDomain[q.domain]) byDomain[q.domain] = { total: 0, correct: 0 };
      byDomain[q.domain].total += 1;

      const sel = answers[q.id];
      if (sel === undefined || sel === null || sel < 0) continue;
      attempted += 1;
      totalAnswered += 1;

      if (evaluated >= maxAttempt) {
        continue; // Over-attempt cap ignored per NTA CSIR-NET rules
      }
      evaluated += 1;

      if (sel === q.correct_index) {
        secCorrect += 1;
        totalCorrect += 1;
        byDomain[q.domain].correct += 1;
      } else {
        secWrong += 1;
        totalWrong += 1;
        wrongIds.push(q.id);
      }
    }

    const secMax = maxAttempt * blueprint.marksPerCorrect;
    const secRaw = secCorrect * blueprint.marksPerCorrect - secWrong * negPenalty;
    const secScore = Number(secRaw.toFixed(3));
    totalMaxScore += secMax;
    totalScore += secScore;

    sections.push({
      section: blueprint.name,
      totalQuestions: questions.length,
      maxAttempt,
      attempted,
      evaluated,
      ignoredOverCap: Math.max(0, attempted - maxAttempt),
      correct: secCorrect,
      wrong: secWrong,
      score: secScore,
      maxScore: secMax,
      marksPerCorrect: blueprint.marksPerCorrect,
      negativePenalty: negPenalty,
    });
  }

  return {
    id: `attempt-${Date.now().toString(36)}-${Math.random().toString(36).slice(2, 6)}`,
    title: opts.title,
    preset: opts.preset,
    total: totalQuestions,
    answered: totalAnswered,
    correct: totalCorrect,
    wrong: totalWrong,
    score: Number(totalScore.toFixed(2)),
    maxScore: Number(totalMaxScore.toFixed(2)),
    negMark: applyNegative ? 0.25 : 0,
    timeSec: opts.timeSec,
    timestamp: Date.now(),
    byDomain,
    wrongIds,
    sections,
  };
}
