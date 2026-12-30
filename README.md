<div align="center">
  <img src="./public/assets/icons/shriradhakrishna-pratispardha-logo.svg" alt="Shriradhakrishna Pratispardha Logo" width="144" height="144" />

  <h1>Shriradhakrishna Pratispardha | श्रीराधाकृष्ण प्रतिस्पर्धा | श्रीराधाकृष्ण-प्रतिस्पर्धा</h1>

  <p><strong>जय श्रीराधाकृष्णः · शुद्धं, सुलभं, सर्वोपयोगि</strong></p>
  <p>
    A 100% free, ad-free, privacy-first, offline-first <strong>Complete Sanskrit Learning, Śāstra–Kāvya Library, Reference, Authoring &amp; Competitive Examination Platform</strong>.<br />
    Curated by Founder <strong>Professor Dr. B. R. Shriradhakrishnasharnam</strong> under the <strong>Shriradhakrishna Software Ecosystem</strong>.
  </p>

  <p>
    <a href="https://shriradhakrishnasharnam-informatics.github.io/shriradhakrishna-pratispardha/"><strong>Launch Live PWA</strong></a> ·
    <a href="https://shriradhakrishnasharnam-informatics.github.io/">Ecosystem Portal</a> ·
    <a href="https://shriradhakrishnasharnam-informatics.github.io/shriradhakrishna-sarvam/">Shriradhakrishna Sarvam</a> ·
    <a href="https://shriradhakrishnasharnam-informatics.github.io/shriradhakrishna-panchangam/">Shriradhakrishna Panchangam</a> ·
    <a href="https://github.com/shriradhakrishnasharnam/sanskrit-sahitya">sanskrit-sahitya Corpus</a>
  </p>
</div>

---

## Core Modules (100% Offline-First, Tablet-First PWA)

- **Home Sanctuary (`मुख्यपृष्ठम्`):** Daily Pañcāṅgam strip, 30-day Sādhanā sprint tracker, Daily Competitive Śāstra Question, Daily Svādhyāya & Kaṇṭhapāṭha Memorizer (54 gems).
- **Sanskrit Praveśa (`प्रवेश-पाठ्यक्रमः`):** 11 progressive Sopāna tiers × 5 interactive lessons (55 lessons) with worked examples, workbook checkmarks & readiness quizzes.
- **Śāstra & Kāvya Library (`पुस्तकालयः`):** Multi-tier reader (Mūla, Padaccheda, Anvaya, Hindi/English Bhāvārtha, Pratīka commentaries), live meter detection, 6 Monographs, 6 Guided Courses, plus adaptive `sanskrit-sahitya` catalog & local `.txt`/`.json` importer.
- **CBT Exam Arena (`परीक्षा-क्षेत्रम्`):** National-exam presets (UGC NET Code 73/25, Assistant Professor, BPSC TRE / TGT-PGT / STET, UPSC CSE Optional, 100-Q mock), custom builder, auto-saved sessions, bilingual toggle, negative marking, grayscale-safe palette shapes & keyboard shortcuts (`1–4`, `N`/`P`, `M`).
- **Mastery Drills (`अभ्यास-शिविरम्`):** 567 unique citation-linked questions across Split-Screen Comprehension, Match-List, Assertion-Reason, Paṅkti/Quote ID, Chronology, Ṭīkā Compare & Vākya-śuddhi.
- **Reference & Labs (`प्रयोगशाला`):** 108 Dhātus × 10 Lakāras + 9 Kṛdantas, Chandas Laghu–Guru Analyzer, Sandhi Lab, Aṣṭādhyāyī Sūtra Koṣa, Śabda-rūpa paradigms, Koṣa lexicon, `लेखनी` Authoring & Print Press, `प्रस्तुति-पटलम्` Lecture Slides, Pañcāṅgam reference & Chronology.
- **Dialogues & Thesis (`सम्भाषण-शोधः`):** 15 graded Sanskrit dialogues & 96 PhD/Vidyāvāridhi writing frames with 1-tap insert into `लेखनी`.
- **Study Atlas (`स्वाध्याय-एटलस`):** 52 Topic Guides, 10 A4 Print-Ready Cheat Sheets & 5 Interactive Lineage Trees.
- **Personal Vault (`व्यक्तिगत-कोशः`):** IndexedDB (`shriradhakrishna_pratispardha_vault`), SM-2 spaced repetition, `त्रुटि-पुस्तिका` Mistake Notebook, SVG domain analytics & Cutoff Estimator.
- **Ācārya Assistant (`आचार्यः`):** Deterministic offline citation-verified lookup (never fabricates quotes) with an optional, disabled-by-default BYOK slot.

## 5 Themes & Accessibility (POCO Pad 5G Ready)

- **अग्नि-स्वर्ण** (Agni Saffron-Gold), **ताडपत्र** (Manuscript Parchment), **नील-आकाश** (Royal Indigo-Cyan), **वन-हरित** (Emerald-Forest), and **उच्च-विपर्यास श्याम-श्वेत** (High-Contrast Grayscale).
- Full trilingual UI (`हिन्दी` | `संस्कृतम्` | `English`), 5-script transliteration (`देवनागरी` | `IAST` | `ISO-15919` | `SLP1` | `ITRANS`), and built-in phonetic Sanskrit typing (`ITRANS` / `HK` / `IAST-Phonetic`).

## Local Development, Tests & Clean-Room Verification

```bash
npm install
npm run typecheck
npm test
npm run build
python3 scripts/validate_packs.py
python3 scripts/check_clean_attribution.py
```

## Generating Additional Original Q&A Packs on Android / Termux

```bash
pkg install python git
git clone https://github.com/shriradhakrishnasharnam/sanskrit-sahitya.git
git clone https://github.com/shriradhakrishnasharnam-informatics/shriradhakrishna-pratispardha.git
python3 shriradhakrishna-pratispardha/scripts/generate_original_qa.py \
  --corpus ./sanskrit-sahitya \
  --out ./shriradhakrishna-pratispardha/public/data/generated-qa.json \
  --count 250
python3 shriradhakrishna-pratispardha/scripts/validate_packs.py
```

## Licensing & Legal Notice

- Licensed under **GNU AGPL-3.0-or-later** — see [`LICENSE`](./LICENSE) and [`NOTICE.md`](./NOTICE.md).
- Contributor License Agreement: [`Shriradhakrishnasharnam-Informatics/.github`](https://github.com/Shriradhakrishnasharnam-Informatics/.github/blob/main/CLA.md).
- Every JSON pack under `public/data/` declares an explicit license (`public-domain`, `CC0-1.0`, `CC-BY-4.0`, or `original-shriradhakrishna-agplv3`).

---

## Enterprise Adoption, Commercial Licensing & Custom Engineering

Using this project in a commercial product, private enterprise environment, or need custom automation or features built around it?

**Shriradhakrishnasharnam Informatics** provides **Commercial Dual-Licensing (AGPLv3 copyleft waivers)**, white-label deployments, private AI workflow automation, and dedicated engineering support.

- **[Book a 15-Min Discovery Call](https://cal.com/shriradhakrishnasharnam/15min)** — Fastest path to scope licensing, pilots, or custom builds
- **[Commercial License Terms](https://github.com/shriradhakrishnasharnam-informatics/.github/blob/main/COMMERCIAL-LICENSE.md)** — Proprietary, SaaS & OEM dual-licensing details
- **[Custom Engineering & Services](https://shriradhakrishnasharnam-informatics.github.io/#work-with-us)** — 7-day audits, 14-day sprints & enterprise engineering
- **[Direct Commercial Inquiry](mailto:shriradhakrishnasharnamji@gmail.com?subject=Commercial%20Inquiry%20-%20shriradhakrishna-pratispardha)** — `shriradhakrishnasharnamji@gmail.com`

---

<div align="center">
  <picture>
  <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/shriradhakrishnasharnam-informatics/.github/main/assets/shriradhakrishnasharnam-informatics-logo-dark.svg" />
  <source media="(prefers-color-scheme: light)" srcset="https://raw.githubusercontent.com/shriradhakrishnasharnam-informatics/.github/main/assets/shriradhakrishnasharnam-informatics-logo-light.svg" />
  <img alt="Shriradhakrishnasharnam Informatics" src="https://raw.githubusercontent.com/shriradhakrishnasharnam-informatics/.github/main/assets/shriradhakrishnasharnam-informatics-logo-light.svg" width="120" />
</picture>
  <p>
    <strong>Connect</strong><br />
    <a href="https://www.youtube.com/Shriradhakrishnasharnam">Official YouTube Channel</a> ·
    <a href="https://www.linkedin.com/company/shriradhakrishnasharnam-informatics">Official LinkedIn</a> ·
    <a href="https://x.com/Shriradhakrsna">Official X</a>
  </p>
  <p>
    <strong>An Initiative of Shriradhakrishnasharnam Informatics</strong><br />
    © 2026 Shriradhakrishnasharnam Informatics · Founder: B. R. Shriradhakrishnasharnam<br />
    <em>Shriradhakrishna Software Ecosystem · GNU AGPL-3.0-or-later</em>
  </p>
</div>
