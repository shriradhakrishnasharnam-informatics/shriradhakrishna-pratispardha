#!/usr/bin/env python3
# Shriradhakrishnasharnam Informatics — Shriradhakrishna Software Ecosystem
# Copyright (C) 2026 Shriradhakrishnasharnam Informatics
# Founder: B. R. Shriradhakrishnasharnam
# SPDX-License-Identifier: AGPL-3.0-or-later

"""Automated clean-room attribution & license hygiene check for Shriradhakrishna Pratispardha."""

import json
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
ALLOWED_LICENSES = {"public-domain", "CC0-1.0", "CC-BY-4.0", "original-shri-agplv3"}

# Block unapproved split brand compounds or stray third-party commercial strings
FORBIDDEN_PATTERNS = [
    (re.compile(r"\b(?:Shri|Sri)[\s\-]+Radha[\s\-]*Krishna\b", re.I), "Split brand compound (use 'Shriradhakrishna')"),
    (re.compile(r"श्री[\u200b\u200c\u200d\s\-]+राधा|राधा[\u200b\u200c\u200d\s\-]+कृष्ण"), "Split Devanagari compound (use 'श्रीराधाकृष्ण')"),
    (re.compile(r"\bShri\s+Software\s+Ecosystem\b", re.I), "Legacy ecosystem name (use 'Shriradhakrishna Software Ecosystem')"),
    (re.compile(r"\bJai\s+(?:Shri|Sri)[\s\-]+Radha[\s\-]*Krishna\b|\bJai\s+(?:Shri|Sri)[\s\-]+Radhakrishna\b", re.I), "Legacy greeting (use 'Jai Shriradhakrishna')"),
]

errors = []
scan_dirs = [ROOT / "src", ROOT / "public", ROOT / "data", ROOT / "js", ROOT / "css"]
scan_files = [ROOT / "README.md", ROOT / "index.html", ROOT / "manifest.json"]

def scan_text_file(path: pathlib.Path):
    if not path.is_file():
        return
    try:
        text = path.read_text(encoding="utf-8")
    except Exception:
        return
    rel = path.relative_to(ROOT)
    for rx, msg in FORBIDDEN_PATTERNS:
        for m in rx.finditer(text):
            # Allow literary references to Radha-Krishna in Jayadeva Gitagovinda description
            if "resources-data.js" in str(rel) and m.group(0) == "राधा-कृष्ण":
                continue
            errors.append(f"{rel}: {msg} -> {m.group(0)!r}")

for f in scan_files:
    scan_text_file(f)

for d in scan_dirs:
    if not d.is_dir():
        continue
    for p in d.rglob("*"):
        if not p.is_file():
            continue
        if p.suffix.lower() in {".js", ".mjs", ".ts", ".tsx", ".css", ".html", ".json", ".md", ".txt"}:
            scan_text_file(p)
        if p.suffix.lower() == ".json" and "public" in p.relative_to(ROOT).parts and "data" in p.relative_to(ROOT).parts:
            try:
                payload = json.loads(p.read_text(encoding="utf-8"))
                lic = payload.get("license") if isinstance(payload, dict) else None
                if lic not in ALLOWED_LICENSES:
                    errors.append(f"{p.relative_to(ROOT)}: missing or invalid license ({lic!r}); expected one of {sorted(ALLOWED_LICENSES)}")
            except Exception as e:
                errors.append(f"{p.relative_to(ROOT)}: invalid JSON ({e})")

if errors:
    print(f"[FAIL] Found {len(errors)} clean-attribution issue(s):")
    for e in errors:
        print("  -", e)
    sys.exit(1)

print("[ok] Shriradhakrishna Pratispardha clean-attribution & compound hygiene check passed.")
