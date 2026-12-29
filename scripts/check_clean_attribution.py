#!/usr/bin/env python3
# Shriradhakrishnasharnam Informatics — Shriradhakrishna Software Ecosystem
# Copyright (C) 2026 Shriradhakrishnasharnam Informatics
# Founder: B. R. Shriradhakrishnasharnam
# SPDX-License-Identifier: AGPL-3.0-or-later

"""Automated clean-room attribution, brand-compound & license hygiene check."""

import json
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
ALLOWED_LICENSES = {
    "public-domain",
    "CC0-1.0",
    "CC-BY-4.0",
    "original-shriradhakrishna-agplv3",
}

FORBIDDEN_PATTERNS = [
    (re.compile(r"\b(?:Shri|Sri)[\s\-]+Radha[\s\-]*Krishna\b", re.I), "Split brand compound (use 'Shriradhakrishna')"),
    (re.compile(r"\bShriradha[\s\-]+Krishna\b", re.I), "Split brand compound (use 'Shriradhakrishna')"),
    (re.compile(r"श्री[\u200b\u200c\s\-]+राधा|राधा[\u200b\u200c\s\-]+कृष्ण"), "Split Devanagari compound (use 'श्रीराधाकृष्ण')"),
    (re.compile(r"\bJai\s+(?:Shri|Sri)[\s\-]+Radha[\s\-]*Krishna\b|\bJai\s+Shri[\s\-]+Radhakrishna\b", re.I), "Legacy greeting (use 'Jai Shriradhakrishna')"),
    (re.compile(r"\bShri\s+Software\s+Ecosystem\b|\bShri\s+Ecosystem\b", re.I), "Legacy ecosystem name (use 'Shriradhakrishna Software Ecosystem')"),
    (re.compile(r"\bShri\s+Pratispardha\b|\bshri-pratispardha\b", re.I), "Legacy app name/slug (use 'Shriradhakrishna Pratispardha' / 'shriradhakrishna-pratispardha')"),
    (re.compile(r"\bShri\s+Panchangam\b|\bshri-panchangam\b", re.I), "Legacy companion name/slug (use 'Shriradhakrishna Panchangam' / 'shriradhakrishna-panchangam')"),
    (re.compile(r"\bShri\s+Sarvam\b|\bshri-sarvam\b", re.I), "Legacy companion name/slug (use 'Shriradhakrishna Sarvam' / 'shriradhakrishna-sarvam')"),
    (re.compile(r"\b(?:Testbook|Unacademy|Byju'?s|Adda247|Toppr|Oliveboard|Gradeup|Drishti\s*IAS|Vajiram|Coursera|Udemy|Duolingo|Quizlet|AnkiWeb|Shiksha|Jagran\s*Josh|SanskritDocuments\.org|Wisdomlib)\b", re.I), "Stray third-party commercial/external platform name"),
    (re.compile(r"B\.?\s*R\.?\s*Shriradhakrishnasharnam\s*[/&]\s*Shriradhakrishnasharnam"), "Legacy copyright separator (use '© 2026 Shriradhakrishnasharnam Informatics · Founder: B. R. Shriradhakrishnasharnam')"),
]

# Files allowed to contain migration/regex definitions or legacy cache names
ALLOW_LEGACY_REGEX_FILES = {
    pathlib.Path("scripts/check_clean_attribution.py"),
    pathlib.Path("src/services/vault.ts"),
    pathlib.Path("src/__tests__/linguistics.test.ts"),
}

SCAN_DIRS = [ROOT / "src", ROOT / "public", ROOT / "data", ROOT / "schemas"]
SCAN_FILES = [ROOT / "README.md", ROOT / "index.html", ROOT / "vite.config.ts"]
TEXT_EXTS = {".ts", ".tsx", ".js", ".mjs", ".css", ".html", ".json", ".md", ".txt", ".yml", ".yaml"}

errors = []


def scan_text(path: pathlib.Path):
    rel = path.relative_to(ROOT)
    if rel in ALLOW_LEGACY_REGEX_FILES:
        return
    try:
        text = path.read_text(encoding="utf-8")
    except Exception:
        return
    for rx, msg in FORBIDDEN_PATTERNS:
        for m in rx.finditer(text):
            errors.append(f"{rel}: {msg} -> {m.group(0)!r}")


for f in SCAN_FILES:
    if f.is_file():
        scan_text(f)

for d in SCAN_DIRS:
    if not d.is_dir():
        continue
    for p in sorted(d.rglob("*")):
        if not p.is_file():
            continue
        if p.suffix.lower() not in TEXT_EXTS:
            continue
        scan_text(p)
        rel_parts = p.relative_to(ROOT).parts
        if p.suffix.lower() == ".json" and "public" in rel_parts and "data" in rel_parts:
            try:
                payload = json.loads(p.read_text(encoding="utf-8"))
                lic = payload.get("license") if isinstance(payload, dict) else None
                if lic not in ALLOWED_LICENSES:
                    errors.append(
                        f"{p.relative_to(ROOT)}: missing or invalid license ({lic!r}); "
                        f"expected one of {sorted(ALLOWED_LICENSES)}"
                    )
            except Exception as exc:
                errors.append(f"{p.relative_to(ROOT)}: invalid JSON ({exc})")

if errors:
    print(f"[FAIL] Found {len(errors)} clean-attribution issue(s):")
    for err in errors[:60]:
        print("  -", err)
    sys.exit(1)

print("[OK] Shriradhakrishna Pratispardha clean-attribution, compound & license check passed.")
