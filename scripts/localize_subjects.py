#!/usr/bin/env python3
# Shriradhakrishnasharnam Informatics — Shriradhakrishna Software Ecosystem
# Copyright (C) 2026 Shriradhakrishnasharnam Informatics
# Founder: B. R. Shriradhakrishnasharnam
# SPDX-License-Identifier: AGPL-3.0-or-later

"""Idempotently populate Hindi (hi) and Classical Sanskrit (sa) localization
across all Physics, Botany, and Computer Science JSON packs:
  - manifest.json (exam_name_hi/sa, subtopics_hi/sa, refreshed exact byte sizes)
  - unit-*.json (language_variants.hi & language_variants.sa on all 15,000 Qs)
  - study-guides.json (29 guides)
  - mnemonics.json (463 mnemonics)
  - cheatsheets.json (12 A4 sheets)
Preserves KaTeX LaTeX delimiters, inline code, numbers, and scientific names.
Leaves public/data/questions-core.json (Sanskrit) completely untouched."""

import json
import pathlib
import re
import sys
import unicodedata

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

from i18n_data.assets_loc import (
    localize_cheatsheet,
    localize_mnemonic_entry,
    localize_study_guide,
)
from i18n_data.stem_templates import localize_question_fields
from i18n_data.terms import EXAM_NAMES, translate_subtopic

SUBJECTS_DIR = ROOT / "public" / "data" / "subjects"
DEV_RE = re.compile(r"[\u0900-\u097F]")


def write_nfc_json(path: pathlib.Path, obj: dict) -> int:
    raw = json.dumps(obj, ensure_ascii=False, separators=(",", ":"))
    raw = unicodedata.normalize("NFC", raw)
    data = raw.encode("utf-8")
    path.write_bytes(data)
    return len(data)


def write_pretty_nfc_json(path: pathlib.Path, obj: dict) -> int:
    raw = json.dumps(obj, ensure_ascii=False, indent=2) + "\n"
    raw = unicodedata.normalize("NFC", raw)
    data = raw.encode("utf-8")
    path.write_bytes(data)
    return len(data)


def process_subject(subj: str) -> None:
    sdir = SUBJECTS_DIR / subj
    if not sdir.is_dir():
        print(f"[SKIP] Missing {sdir}")
        return

    # 1. Unit shards
    unit_files = sorted(sdir.glob("unit-*.json"))
    unit_bytes = {}
    q_total = 0
    hi_matched = 0
    sa_matched = 0
    hi_dev_ok = 0
    sa_dev_ok = 0
    unmatched_samples = []

    for uf in unit_files:
        doc = json.loads(uf.read_text(encoding="utf-8"))
        for q in doc.get("questions", []):
            q_total += 1
            hi_var, ok_hi = localize_question_fields(q, "hi")
            sa_var, ok_sa = localize_question_fields(q, "sa")
            if ok_hi:
                hi_matched += 1
            elif len(unmatched_samples) < 8:
                unmatched_samples.append(q.get("stem", "")[:110])
            if ok_sa:
                sa_matched += 1
            if DEV_RE.search(hi_var["stem"]) and DEV_RE.search(hi_var["explanation"]):
                hi_dev_ok += 1
            if DEV_RE.search(sa_var["stem"]) and DEV_RE.search(sa_var["explanation"]):
                sa_dev_ok += 1
            lv = q.get("language_variants") or {}
            lv["hi"] = hi_var
            lv["sa"] = sa_var
            q["language_variants"] = lv
        unit_bytes[uf.name] = write_nfc_json(uf, doc)

    # 2. Study guides
    guides_path = sdir / "study-guides.json"
    guides_doc = json.loads(guides_path.read_text(encoding="utf-8"))
    guides_doc["guides"] = [localize_study_guide(g) for g in guides_doc.get("guides", [])]
    guides_bytes = write_pretty_nfc_json(guides_path, guides_doc)

    # 3. Mnemonics
    mns_path = sdir / "mnemonics.json"
    mns_doc = json.loads(mns_path.read_text(encoding="utf-8"))
    mns_doc["mnemonics"] = [localize_mnemonic_entry(m) for m in mns_doc.get("mnemonics", [])]
    mns_bytes = write_pretty_nfc_json(mns_path, mns_doc)

    # 4. Cheat sheets
    cs_path = sdir / "cheatsheets.json"
    cs_doc = json.loads(cs_path.read_text(encoding="utf-8"))
    cs_doc["cheatsheets"] = [localize_cheatsheet(c) for c in cs_doc.get("cheatsheets", [])]
    cs_bytes = write_pretty_nfc_json(cs_path, cs_doc)

    # 5. Manifest (update exam_name_hi/sa, subtopics_hi/sa, exact byte sizes)
    man_path = sdir / "manifest.json"
    man = json.loads(man_path.read_text(encoding="utf-8"))
    ex_hi, ex_sa = EXAM_NAMES.get(subj, (man.get("exam_name", ""), man.get("exam_name", "")))
    man["exam_name_hi"] = unicodedata.normalize("NFC", ex_hi)
    man["exam_name_sa"] = unicodedata.normalize("NFC", ex_sa)

    total_bytes = 0
    for u in man.get("units", []):
        fn = u.get("file", "")
        if fn in unit_bytes:
            u["bytes"] = unit_bytes[fn]
            total_bytes += unit_bytes[fn]
        subs = u.get("subtopics", [])
        u["subtopics_hi"] = [unicodedata.normalize("NFC", translate_subtopic(s, "hi")) for s in subs]
        u["subtopics_sa"] = [unicodedata.normalize("NFC", translate_subtopic(s, "sa")) for s in subs]

    man["total_bytes"] = total_bytes
    man["study_guides_bytes"] = guides_bytes
    man["mnemonics_bytes"] = mns_bytes
    man["cheatsheets_bytes"] = cs_bytes
    write_pretty_nfc_json(man_path, man)

    print(
        f"[{subj}] Qs={q_total:,} | tmpl_hit hi={hi_matched}/{q_total} ({100*hi_matched/max(1,q_total):.1f}%) "
        f"sa={sa_matched}/{q_total} ({100*sa_matched/max(1,q_total):.1f}%) | "
        f"dev_ok hi={hi_dev_ok} sa={sa_dev_ok} | "
        f"units={total_bytes/1024/1024:.2f}MB guides={guides_bytes/1024:.1f}KB "
        f"mns={mns_bytes/1024:.1f}KB sheets={cs_bytes/1024:.1f}KB"
    )
    if unmatched_samples:
        print(f"  unmatched samples ({subj}):")
        for s in unmatched_samples[:5]:
            print(f"    - {s!r}")


def main() -> int:
    for subj in ("physics", "botany", "computer-science"):
        process_subject(subj)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
