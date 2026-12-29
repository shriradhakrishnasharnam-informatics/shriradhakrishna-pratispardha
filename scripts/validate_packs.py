#!/usr/bin/env python3
# Shriradhakrishnasharnam Informatics — Shriradhakrishna Software Ecosystem
# Copyright (C) 2026 Shriradhakrishnasharnam Informatics
# Founder: B. R. Shriradhakrishnasharnam
# SPDX-License-Identifier: AGPL-3.0-or-later

"""Validate all JSON data packs under public/data/ for UTF-8 NFC, unique IDs,
citations, licenses, answer indices, and duplicate normalized stems."""

import json
import pathlib
import re
import sys
import unicodedata

ROOT = pathlib.Path(__file__).resolve().parent.parent
DATA_DIR = ROOT / "public" / "data"
ALLOWED_LICENSES = {
    "public-domain",
    "CC0-1.0",
    "CC-BY-4.0",
    "original-shriradhakrishna-agplv3",
}
VALID_TYPES = {
    "mcq",
    "match_list",
    "assertion_reason",
    "statements_ae",
    "passage_child",
    "pangkti",
    "chronology",
    "tika_compare",
    "vakyashuddhi",
}
VALID_TRACKS = {"net-73", "net-25", "ap-sanskrit", "tgt-pgt", "upsc-opt", "phd"}


def norm_stem(s: str) -> str:
    s = unicodedata.normalize("NFC", s or "").lower()
    s = re.sub(r"[\s।॥,;:.!?\"'“”‘’()\[\]{}\-—–]+", "", s)
    return s


def main() -> int:
    if not DATA_DIR.is_dir():
        print(f"[FAIL] Missing data directory: {DATA_DIR}")
        return 1

    errors = []
    seen_q_ids = set()
    seen_stems = set()
    total_files = 0
    total_questions = 0

    for p in sorted(DATA_DIR.glob("*.json")):
        total_files += 1
        raw = p.read_text(encoding="utf-8")
        if raw != unicodedata.normalize("NFC", raw):
            errors.append(f"{p.name}: not UTF-8 NFC normalized")
        try:
            obj = json.loads(raw)
        except Exception as exc:
            errors.append(f"{p.name}: JSON parse error: {exc}")
            continue

        if not isinstance(obj, dict):
            errors.append(f"{p.name}: root JSON must be an object")
            continue
        lic = obj.get("license")
        if lic not in ALLOWED_LICENSES:
            errors.append(f"{p.name}: invalid or missing license {lic!r}")

        if "questions" in obj and isinstance(obj["questions"], list):
            for idx, q in enumerate(obj["questions"]):
                total_questions += 1
                qid = q.get("id", "")
                if not qid or qid in seen_q_ids:
                    errors.append(f"{p.name}[{idx}]: empty or duplicate question id {qid!r}")
                seen_q_ids.add(qid)
                if q.get("type") not in VALID_TYPES:
                    errors.append(f"{p.name}[{qid}]: invalid type {q.get('type')!r}")
                if not isinstance(q.get("options"), list) or len(q["options"]) != 4:
                    errors.append(f"{p.name}[{qid}]: options must have exactly 4 items")
                ci = q.get("correct_index")
                if not isinstance(ci, int) or ci < 0 or ci > 3:
                    errors.append(f"{p.name}[{qid}]: invalid correct_index {ci!r}")
                tracks = q.get("track") or []
                if not tracks or any(t not in VALID_TRACKS for t in tracks):
                    errors.append(f"{p.name}[{qid}]: invalid track list {tracks!r}")
                cit = q.get("citation") or {}
                if not cit.get("work_title") or not cit.get("locus"):
                    errors.append(f"{p.name}[{qid}]: missing citation work_title/locus")
                if q.get("license") not in ALLOWED_LICENSES:
                    errors.append(f"{p.name}[{qid}]: invalid question license {q.get('license')!r}")
                stem_key = norm_stem(q.get("stem", ""))
                if not stem_key:
                    errors.append(f"{p.name}[{qid}]: empty stem")
                elif stem_key in seen_stems:
                    errors.append(f"{p.name}[{qid}]: duplicate normalized stem")
                seen_stems.add(stem_key)

    if errors:
        print(f"[FAIL] {len(errors)} validation error(s) across {total_files} file(s):")
        for e in errors[:50]:
            print("  -", e)
        return 1

    print(f"[OK] Validated {total_files} JSON pack(s) and {total_questions} unique question(s) (UTF-8 NFC, licenses, citations, 0 duplicates).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
