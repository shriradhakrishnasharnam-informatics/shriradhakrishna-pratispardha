/*
 * Shriradhakrishnasharnam Informatics — Shriradhakrishna Software Ecosystem
 * Copyright (C) 2026 Shriradhakrishnasharnam Informatics
 * Founder: B. R. Shriradhakrishnasharnam
 * SPDX-License-Identifier: AGPL-3.0-or-later
 */

import React from 'react';
import type { IconStyle } from '../types/models';

export type IconName =
  | 'home' | 'book' | 'library' | 'pyq' | 'exam' | 'drills' | 'tools'
  | 'dialogue' | 'atlas' | 'vault' | 'acharya' | 'settings'
  | 'search' | 'sun' | 'moon' | 'contrast' | 'volume' | 'print' | 'backup';

const PATHS: Record<IconName, string> = {
  home: 'M3 10.5L12 3l9 7.5V20a1 1 0 0 1-1 1h-5v-6H9v6H4a1 1 0 0 1-1-1v-9.5z',
  book: 'M4 5.5A2.5 2.5 0 0 1 6.5 3H20v16H6.5A2.5 2.5 0 0 0 4 21.5v-16zM4 19a2 2 0 0 1 2-2h14',
  library: 'M4 19.5V5a2 2 0 0 1 2-2h3v16H6a2 2 0 0 0-2 2zm7-16h3v16h-3zm7 0h2a2 2 0 0 1 2 2v14h-4z',
  pyq: 'M6 2h9l5 5v13a2 2 0 0 1-2 2H6a2 2 0 0 1-2-2V4a2 2 0 0 1 2-2zm8 1v5h5M8 12h8M8 16h5',
  exam: 'M9 3h6l1 2h3a1 1 0 0 1 1 1v14a1 1 0 0 1-1 1H5a1 1 0 0 1-1-1V6a1 1 0 0 1 1-1h3l1-2zm0 9l2 2 4-4',
  drills: 'M13 2L4 14h7l-1 8 10-12h-7l0-8z',
  tools: 'M14.7 6.3a1 1 0 0 0 0 1.4l1.6 1.6a1 1 0 0 0 1.4 0l3.77-3.77a6 6 0 0 1-7.94 7.94l-6.91 6.91a2.12 2.12 0 0 1-3-3l6.91-6.91a6 6 0 0 1 7.94-7.94l-3.76 3.76z',
  dialogue: 'M21 15a2 2 0 0 1-2 2H7l-4 4V5a2 2 0 0 1 2-2h14a2 2 0 0 1 2 2z',
  atlas: 'M12 2a10 10 0 1 0 0 20 10 10 0 0 0 0-20zm0 0v20M2 12h20',
  vault: 'M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z',
  acharya: 'M12 3a6 6 0 0 1 4 10.5V17H8v-3.5A6 6 0 0 1 12 3zm-3 18h6m-5-2h4',
  settings: 'M12 15a3 3 0 1 0 0-6 3 3 0 0 0 0 6zm7.4-2.5l1.6-1.2-1.6-2.8-1.9.4a6 6 0 0 0-1.4-.8L15.6 6h-3.2l-.5 2.1a6 6 0 0 0-1.4.8l-1.9-.4L7 11.3l1.6 1.2a6 6 0 0 0 0 1.6L7 15.3l1.6 2.8 1.9-.4a6 6 0 0 0 1.4.8l.5 2.1h3.2l.5-2.1a6 6 0 0 0 1.4-.8l1.9.4 1.6-2.8-1.6-1.2a6 6 0 0 0 0-1.6z',
  search: 'M11 19a8 8 0 1 0 0-16 8 8 0 0 0 0 16zm10 2l-4.35-4.35',
  sun: 'M12 16a4 4 0 1 0 0-8 4 4 0 0 0 0 8zm0-14v2m0 16v2M4.9 4.9l1.4 1.4m11.4 11.4l1.4 1.4M2 12h2m16 0h2M4.9 19.1l1.4-1.4m11.4-11.4l1.4-1.4',
  moon: 'M21 12.8A9 9 0 1 1 11.2 3 7 7 0 0 0 21 12.8z',
  contrast: 'M12 21a9 9 0 1 0 0-18 9 9 0 0 0 0 18zm0-18v18',
  volume: 'M11 5L6 9H2v6h4l5 4V5zm4.5 3.5a5 5 0 0 1 0 7m2.8-9.8a9 9 0 0 1 0 12.6',
  print: 'M6 9V2h12v7M6 18H4a2 2 0 0 1-2-2v-5a2 2 0 0 1 2-2h16a2 2 0 0 1 2 2v5a2 2 0 0 1-2 2h-2M6 14h12v8H6z',
  backup: 'M12 3v12m0 0l-4-4m4 4l4-4M4 17v2a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2v-2',
};

export const Icon: React.FC<{ name: IconName; size?: number; style?: IconStyle }> = ({
  name,
  size = 20,
  style = 'filled-gradient',
}) => {
  const gradId = `ig-${name}`;
  const isMono = style === 'monochrome';
  return (
    <svg width={size} height={size} viewBox="0 0 24 24" fill="none" aria-hidden="true">
      {!isMono && (
        <defs>
          <linearGradient id={gradId} x1="0%" y1="0%" x2="100%" y2="100%">
            <stop offset="0%" stopColor="var(--accent-1)" />
            <stop offset="100%" stopColor="var(--accent-3)" />
          </linearGradient>
        </defs>
      )}
      <path
        d={PATHS[name]}
        fill={style === 'filled-gradient' || style === 'duotone-glass' ? (isMono ? 'currentColor' : `url(#${gradId})`) : 'none'}
        fillOpacity={style === 'duotone-glass' ? 0.24 : style === 'filled-gradient' ? 0.2 : 0}
        stroke={isMono ? 'currentColor' : style === 'gradient-stroke' ? `url(#${gradId})` : 'currentColor'}
        strokeWidth={style === 'gradient-stroke' ? 2.2 : 1.9}
        strokeLinecap="round"
        strokeLinejoin="round"
      />
    </svg>
  );
};

/**
 * Bespoke, luxury-minimalist Official YouTube Channel emblem:
 * rounded squircle frame with delicate royal-garnet-gold bevel, subtle
 * broadcast resonance arcs, and optically centered rounded play glyph.
 */
export const OfficialChannelIcon: React.FC<{ size?: number }> = ({ size = 20 }) => (
  <svg
    className="yt-polished-icon"
    width={size}
    height={size}
    viewBox="0 0 28 28"
    fill="none"
    aria-hidden="true"
  >
    <defs>
      <linearGradient id="srk-ch-grad" x1="0%" y1="0%" x2="100%" y2="100%">
        <stop offset="0%" stopColor="#9B1C31" />
        <stop offset="55%" stopColor="#B83227" />
        <stop offset="100%" stopColor="#D97706" />
      </linearGradient>
    </defs>
    <rect x="1.5" y="1.5" width="25" height="25" rx="7.5" fill="url(#srk-ch-grad)" stroke="#F4C95D" strokeOpacity="0.65" strokeWidth="1.2" />
    <path d="M18.2 9.4a6.8 6.8 0 0 1 0 9.2" stroke="#FFF6DE" strokeOpacity="0.48" strokeWidth="1.35" strokeLinecap="round" />
    <path d="M11 9.8a1.1 1.1 0 0 1 1.65-.95l6.25 4.2a1.1 1.1 0 0 1 0 1.9l-6.25 4.2A1.1 1.1 0 0 1 11 18.2V9.8z" fill="#FFFDF7" />
  </svg>
);
