/*
 * Shriradhakrishnasharnam Informatics — Shriradhakrishna Software Ecosystem
 * Copyright (C) 2026 Shriradhakrishnasharnam Informatics
 * Founder: B. R. Shriradhakrishnasharnam
 * SPDX-License-Identifier: AGPL-3.0-or-later
 */

import React from 'react';
import { useApp } from '../app/AppContext';
import { t } from '../i18n';
import { LinkedInIcon, OfficialChannelIcon, XIcon } from './Icons';

interface ConnectSectionProps {
  compact?: boolean;
}

/**
 * Separate Connect section containing exactly three official links:
 * Official YouTube Channel, LinkedIn, and X.
 */
export const ConnectSection: React.FC<ConnectSectionProps> = ({ compact = false }) => {
  const { prefs } = useApp();
  const heading = t(prefs.lang, 'connectHeading');
  const ytLabel = t(prefs.lang, 'officialChannel');

  return (
    <section
      className={`srk-connect-section no-print ${compact ? 'srk-connect-compact' : ''}`}
      aria-label={heading}
    >
      <h3 className={`srk-connect-title ${prefs.lang === 'en' ? 'is-latin' : ''}`}>{heading}</h3>
      <div className="srk-connect-links">
        <a
          className="srk-connect-pill"
          href="https://www.youtube.com/Shriradhakrishnasharnam"
          target="_blank"
          rel="noopener noreferrer"
          title="https://www.youtube.com/Shriradhakrishnasharnam"
        >
          <OfficialChannelIcon size={20} />
          <span>{ytLabel}</span>
        </a>
        <a
          className="srk-connect-pill"
          href="https://www.linkedin.com/company/shriradhakrishnasharnam-informatics"
          target="_blank"
          rel="noopener noreferrer"
          title="https://www.linkedin.com/company/shriradhakrishnasharnam-informatics"
        >
          <LinkedInIcon size={20} />
          <span>{t(prefs.lang, 'officialLinkedIn')}</span>
        </a>
        <a
          className="srk-connect-pill"
          href="https://x.com/Shriradhakrsna"
          target="_blank"
          rel="noopener noreferrer"
          title="https://x.com/Shriradhakrsna"
        >
          <XIcon size={20} />
          <span>{t(prefs.lang, 'officialX')}</span>
        </a>
      </div>
    </section>
  );
};
