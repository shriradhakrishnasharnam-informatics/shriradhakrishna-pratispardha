/*
 * Shriradhakrishnasharnam Informatics — Shriradhakrishna Software Ecosystem
 * Copyright (C) 2026 Shriradhakrishnasharnam Informatics
 * Founder: B. R. Shriradhakrishnasharnam
 * SPDX-License-Identifier: AGPL-3.0-or-later
 */

import React, { useMemo } from 'react';
import katex from 'katex';

interface Segment {
  kind: 'text' | 'inline' | 'display';
  value: string;
}

/**
 * Splits prose containing $$...$$ (display) and $...$ (inline) KaTeX delimiters.
 * Handles escaped \$ literals safely without breaking currency or shell examples.
 */
export function splitMathSegments(input: string): Segment[] {
  if (!input || !input.includes('$')) {
    return [{ kind: 'text', value: input ?? '' }];
  }
  const out: Segment[] = [];
  let buf = '';
  let i = 0;
  const n = input.length;

  const flushText = () => {
    if (buf) {
      out.push({ kind: 'text', value: buf });
      buf = '';
    }
  };

  while (i < n) {
    const ch = input[i];
    if (ch === '\\' && input[i + 1] === '$') {
      buf += '$';
      i += 2;
      continue;
    }
    if (ch === '$' && input[i + 1] === '$') {
      const end = input.indexOf('$$', i + 2);
      if (end !== -1 && end > i + 2) {
        flushText();
        out.push({ kind: 'display', value: input.slice(i + 2, end).trim() });
        i = end + 2;
        continue;
      }
    }
    if (ch === '$') {
      let end = i + 1;
      while (end < n) {
        if (input[end] === '\\' && input[end + 1] === '$') {
          end += 2;
          continue;
        }
        if (input[end] === '$') break;
        if (input[end] === '\n') {
          end = -1;
          break;
        }
        end += 1;
      }
      if (end !== -1 && end < n && end > i + 1) {
        flushText();
        out.push({ kind: 'inline', value: input.slice(i + 1, end).trim() });
        i = end + 1;
        continue;
      }
    }
    buf += ch;
    i += 1;
  }
  flushText();
  return out;
}

export function hasMathDelimiters(input: string): boolean {
  return splitMathSegments(input).some((seg) => seg.kind !== 'text');
}

export function renderLatexToHtml(tex: string, displayMode: boolean): string {
  try {
    return katex.renderToString(tex, {
      displayMode,
      throwOnError: false,
      strict: 'ignore',
      trust: false,
      output: 'htmlAndMathml',
    });
  } catch {
    return tex;
  }
}

export const MathText: React.FC<{
  text: string;
  className?: string;
  style?: React.CSSProperties;
  as?: 'span' | 'div' | 'p';
}> = ({ text, className, style, as = 'span' }) => {
  const segments = useMemo(() => splitMathSegments(text ?? ''), [text]);
  const Tag = as;

  return (
    <Tag className={className} style={style}>
      {segments.map((seg, idx) => {
        if (seg.kind === 'text') {
          return <React.Fragment key={idx}>{seg.value}</React.Fragment>;
        }
        const html = renderLatexToHtml(seg.value, seg.kind === 'display');
        if (seg.kind === 'display') {
          return (
            <span
              key={idx}
              className="srk-math-display"
              dangerouslySetInnerHTML={{ __html: html }}
            />
          );
        }
        return (
          <span
            key={idx}
            className="srk-math-inline"
            dangerouslySetInnerHTML={{ __html: html }}
          />
        );
      })}
    </Tag>
  );
};
