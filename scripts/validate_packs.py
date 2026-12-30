#!/usr/bin/env python3
# Shriradhakrishnasharnam Informatics — Shriradhakrishna Software Ecosystem
# Copyright (C) 2026 Shriradhakrishnasharnam Informatics
# Founder: B. R. Shriradhakrishnasharnam
# SPDX-License-Identifier: AGPL-3.0-or-later

"""Validate all JSON data packs under public/data/ (including sharded subject
packs under public/data/subjects/) for UTF-8 NFC, unique IDs, citations,
licenses, answer indices, balanced KaTeX LaTeX delimiters, mnemonics, and zero
duplicate normalized stems across all subjects."""

import hashlib
import json
import pathlib
import re
import sys
import unicodedata

ROOT = pathlib.Path(__file__).resolve().parent.parent
DATA_DIR = ROOT / "public" / "data"
SUBJECTS_DIR = DATA_DIR / "subjects"
ALLOWED_LICENSES = {
    "public-domain",
    "CC0-1.0",
    "CC-BY-4.0",
    "original-shriradhakrishna-agplv3",
}
VALID_TYPES = {
    "mcq",
    "numerical_mcq",
    "match_list",
    "assertion_reason",
    "statements_ae",
    "passage_child",
    "pangkti",
    "chronology",
    "tika_compare",
    "vakyashuddhi",
    "multi_concept",
}
VALID_TRACKS = {
    "net-73",
    "net-25",
    "ap-sanskrit",
    "tgt-pgt",
    "upsc-opt",
    "phd",
    "csir-net-physics",
    "ugc-csir-net-botany",
    "ugc-net-cs",
}
VALID_SUBJECTS = {"sanskrit", "physics", "botany", "computer-science"}


def norm_stem_hash(s: str) -> str:
    s = unicodedata.normalize("NFC", s or "").lower()
    s = re.sub(r"[\s।॥,;:.!?\"'“”‘’()\[\]{}\-—–]+", "", s)
    if not s:
        return ""
    return hashlib.sha256(s.encode("utf-8")).hexdigest()


def balanced_latex(text: str) -> bool:
    if not text or "$" not in text:
        return True
    s = text.replace("\\$", "")
    if s.count("$$") % 2 != 0:
        return False
    return s.replace("$$", "").count("$") % 2 == 0


def validate_json_file(
    p: pathlib.Path,
    seen_q_ids: set,
    seen_stems: set,
    errors: list,
    is_subject_pack: bool = False,
) -> tuple:
    rel = str(p.relative_to(ROOT))
    raw = p.read_text(encoding="utf-8")
    if raw != unicodedata.normalize("NFC", raw):
        errors.append(f"{rel}: not UTF-8 NFC normalized")
    try:
        obj = json.loads(raw)
    except Exception as exc:
        errors.append(f"{rel}: JSON parse error: {exc}")
        return 0, 0

    if not isinstance(obj, dict):
        errors.append(f"{rel}: root JSON must be an object")
        return 0, 0
    lic = obj.get("license")
    if lic not in ALLOWED_LICENSES:
        errors.append(f"{rel}: invalid or missing license {lic!r}")

    q_count = 0
    mn_count = 0

    if "questions" in obj and isinstance(obj["questions"], list):
        for idx, q in enumerate(obj["questions"]):
            q_count += 1
            qid = q.get("id", "")
            if not qid or qid in seen_q_ids:
                errors.append(f"{rel}[{idx}]: empty or duplicate question id {qid!r}")
            seen_q_ids.add(qid)
            if q.get("type") not in VALID_TYPES:
                errors.append(f"{rel}[{qid}]: invalid type {q.get('type')!r}")
            opts = q.get("options")
            if not isinstance(opts, list) or len(opts) != 4:
                errors.append(f"{rel}[{qid}]: options must have exactly 4 items")
            elif len({str(o).strip() for o in opts}) != 4 and is_subject_pack:
                errors.append(f"{rel}[{qid}]: duplicate options found")
            ci = q.get("correct_index")
            if not isinstance(ci, int) or ci < 0 or ci > 3:
                errors.append(f"{rel}[{qid}]: invalid correct_index {ci!r}")
            tracks = q.get("track") or []
            if not tracks or any(t not in VALID_TRACKS for t in tracks):
                errors.append(f"{rel}[{qid}]: invalid track list {tracks!r}")
            cit = q.get("citation") or {}
            if not cit.get("work_title") or not cit.get("locus"):
                errors.append(f"{rel}[{qid}]: missing citation work_title/locus")
            if q.get("license") not in ALLOWED_LICENSES:
                errors.append(f"{rel}[{qid}]: invalid question license {q.get('license')!r}")
            if not (q.get("explanation") or "").strip():
                errors.append(f"{rel}[{qid}]: empty explanation")
            if is_subject_pack:
                if q.get("subject") not in VALID_SUBJECTS:
                    errors.append(f"{rel}[{qid}]: invalid subject {q.get('subject')!r}")
                if not (q.get("mnemonic") or "").strip():
                    errors.append(f"{rel}[{qid}]: missing mnemonic")
                if not (q.get("exam_trap_note") or "").strip():
                    errors.append(f"{rel}[{qid}]: missing exam_trap_note")
                if q.get("license") != "original-shriradhakrishna-agplv3":
                    errors.append(f"{rel}[{qid}]: subject pack must use original-shriradhakrishna-agplv3")
                for field in (q.get("stem", ""), q.get("explanation", ""), q.get("mnemonic", ""), q.get("formula_or_key_fact", ""), *(opts or [])):
                    if not balanced_latex(str(field)):
                        errors.append(f"{rel}[{qid}]: unbalanced LaTeX delimiters in {str(field)[:80]!r}")
                lv = q.get("language_variants") or {}
                for lc in ("hi", "sa"):
                    v = lv.get(lc)
                    if not isinstance(v, dict):
                        errors.append(f"{rel}[{qid}]: missing language_variants.{lc}")
                        continue
                    v_stem = str(v.get("stem", ""))
                    v_expl = str(v.get("explanation", ""))
                    v_opts = v.get("options")
                    if not re.search(r"[\u0900-\u097F]", v_stem):
                        errors.append(f"{rel}[{qid}]: language_variants.{lc}.stem missing Devanagari")
                    if not re.search(r"[\u0900-\u097F]", v_expl):
                        errors.append(f"{rel}[{qid}]: language_variants.{lc}.explanation missing Devanagari")
                    if not isinstance(v_opts, list) or len(v_opts) != 4:
                        errors.append(f"{rel}[{qid}]: language_variants.{lc}.options must have 4 items")
                    elif len({str(o).strip() for o in v_opts}) != 4:
                        errors.append(f"{rel}[{qid}]: duplicate options in language_variants.{lc}")
                    for field in (v_stem, v_expl, str(v.get("mnemonic", "")), str(v.get("exam_trap_note", "")), str(v.get("formula_or_key_fact", "")), *(v_opts or [])):
                        if not balanced_latex(str(field)):
                            errors.append(f"{rel}[{qid}]: unbalanced LaTeX in {lc} field {str(field)[:80]!r}")

            stem_hash = norm_stem_hash(q.get("stem", ""))
            if not stem_hash:
                errors.append(f"{rel}[{qid}]: empty stem")
            elif stem_hash in seen_stems:
                errors.append(f"{rel}[{qid}]: duplicate normalized stem")
            seen_stems.add(stem_hash)

    if "mnemonics" in obj and isinstance(obj["mnemonics"], list):
        mn_count = len(obj["mnemonics"])
        for idx, m in enumerate(obj["mnemonics"]):
            if not m.get("id") or not m.get("hook") or not m.get("title"):
                errors.append(f"{rel}[mn:{idx}]: incomplete mnemonic entry")

    return q_count, mn_count


def main() -> int:
    if not DATA_DIR.is_dir():
        print(f"[FAIL] Missing data directory: {DATA_DIR}")
        return 1

    errors = []
    seen_q_ids = set()
    seen_stems = set()
    total_files = 0
    total_questions = 0
    subject_totals = {}
    mnemonic_totals = {}

    for p in sorted(DATA_DIR.glob("*.json")):
        total_files += 1
        qc, mc = validate_json_file(p, seen_q_ids, seen_stems, errors, is_subject_pack=False)
        total_questions += qc

    if SUBJECTS_DIR.is_dir():
        for subj_dir in sorted(SUBJECTS_DIR.iterdir()):
            if not subj_dir.is_dir():
                continue
            s_q = 0
            s_m = 0
            for p in sorted(subj_dir.glob("*.json")):
                total_files += 1
                qc, mc = validate_json_file(p, seen_q_ids, seen_stems, errors, is_subject_pack=True)
                s_q += qc
                s_m += mc
                total_questions += qc
            subject_totals[subj_dir.name] = s_q
            mnemonic_totals[subj_dir.name] = s_m

    if errors:
        print(f"[FAIL] {len(errors)} validation error(s) across {total_files} file(s):")
        for e in errors[:60]:
            print("  -", e)
        return 1

    print(f"[OK] Validated {total_files} JSON pack(s) and {total_questions:,} unique question(s) (UTF-8 NFC, licenses, citations, balanced KaTeX, 0 duplicates).")
    for s_name, s_cnt in subject_totals.items():
        print(f"   Subject '{s_name}': {s_cnt:,} unique Qs, {mnemonic_totals.get(s_name, 0)} mnemonics")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
