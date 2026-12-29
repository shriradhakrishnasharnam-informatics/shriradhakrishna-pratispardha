# Contributing to Shriradhakrishna Pratispardha

```text
Shriradhakrishnasharnam Informatics — Shriradhakrishna Software Ecosystem
Copyright (C) 2026 Shriradhakrishnasharnam Informatics
Founder: B. R. Shriradhakrishnasharnam
SPDX-License-Identifier: AGPL-3.0-or-later
```

Thank you for contributing to open, ad-free, verifiable Sanskrit scholarship!

## Clean-Room & Attribution Requirements

1. Only submit **public-domain primary texts** or **freshly authored original** explanations, dialogues, tutorials, and MCQs. Never paste copyrighted modern notes or proprietary question banks.
2. Every JSON pack added under `public/data/` must declare `"license"` as one of `public-domain`, `CC0-1.0`, `CC-BY-4.0`, or `original-shriradhakrishna-agplv3` and include explicit Grantha/Adhyāya/Sūtra/Śloka citations.
3. Keep **`Shriradhakrishna`**, **`shriradhakrishna`**, and **`श्रीराधाकृष्ण`** as single, unbreakable compound words across all languages (`EN`, `हिन्दी`, `संस्कृतम्`).
4. Never commit `AGENTS.md` or `GEMINI.md` into this repository.

## Before Opening a Pull Request

Run all checks locally:

```bash
npm run typecheck
npm test
npm run build
python3 scripts/validate_packs.py
python3 scripts/check_clean_attribution.py
```

By contributing, you agree to the organization's Contributor License Agreement at `https://github.com/Shriradhakrishnasharnam-Informatics/.github/blob/main/CLA.md`.
