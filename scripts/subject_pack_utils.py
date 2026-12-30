#!/usr/bin/env python3
# Shriradhakrishnasharnam Informatics — Shriradhakrishna Software Ecosystem
# Copyright (C) 2026 Shriradhakrishnasharnam Informatics
# Founder: B. R. Shriradhakrishnasharnam
# SPDX-License-Identifier: AGPL-3.0-or-later

"""Shared deterministic verification, deduplication, LaTeX-balance, and shard
writer utilities for Shriradhakrishna Pratispardha subject packs."""

import hashlib
import json
import pathlib
import random
import re
import unicodedata
from typing import Dict, List, Set, Tuple

ROOT = pathlib.Path(__file__).resolve().parent.parent
SUBJECTS_DIR = ROOT / "public" / "data" / "subjects"
LICENSE_ID = "original-shriradhakrishna-agplv3"
VERSION = "1.0.0"

ALLOWED_TYPES = {
    "mcq",
    "numerical_mcq",
    "match_list",
    "assertion_reason",
    "statements_ae",
    "multi_concept",
}


def nfc(s: str) -> str:
    return unicodedata.normalize("NFC", str(s))


def norm_stem_key(s: str) -> str:
    s = unicodedata.normalize("NFC", s or "").lower()
    s = re.sub(r"[\s।॥,;:.!?\"'“”‘’()\[\]{}\-—–]+", "", s)
    return hashlib.sha256(s.encode("utf-8")).hexdigest()


def check_balanced_latex(text: str) -> bool:
    if not text or "$" not in text:
        return True
    s = text.replace("\\$", "")
    # Remove $$ blocks first
    dd = s.count("$$")
    if dd % 2 != 0:
        return False
    s_no_dd = s.replace("$$", "")
    return s_no_dd.count("$") % 2 == 0


def make_options(
    rng: random.Random, correct: str, distractors: List[str]
) -> Tuple[List[str], int]:
    """Return 4 unique options with deterministic shuffled correct index."""
    c = nfc(correct).strip()
    seen = {c}
    clean_d: List[str] = []
    for d in distractors:
        ds = nfc(d).strip()
        if ds and ds not in seen:
            seen.add(ds)
            clean_d.append(ds)
    assert len(clean_d) >= 3, f"Need >=3 unique distractors for {c!r}, got {clean_d!r}"
    opts = [c] + clean_d[:3]
    rng.shuffle(opts)
    return opts, opts.index(c)


class BankBuilder:
    def __init__(self, subject: str, track: str, seed: int):
        self.subject = subject
        self.track = track
        self.rng = random.Random(seed)
        self.seen_stems: Set[str] = set()
        self.seen_ids: Set[str] = set()
        self.unit_buckets: Dict[int, List[dict]] = {}
        self.unit_counter: Dict[int, int] = {}

    def add_q(
        self,
        unit_num: int,
        unit_title: str,
        subtopic: str,
        exam_section: str,
        difficulty: int,
        qtype: str,
        stem: str,
        correct: str,
        distractors: List[str],
        explanation: str,
        mnemonic: str,
        exam_trap_note: str,
        formula_or_key_fact: str,
        work_title: str,
        locus: str,
        tags: List[str],
        hi_hint: str = "",
        list_a: List[str] = None,
        list_b: List[str] = None,
        statements: List[str] = None,
        source_kind: str = "original",
    ) -> bool:
        assert qtype in ALLOWED_TYPES, f"Bad type: {qtype}"
        stem_nfc = nfc(stem).strip()
        key = norm_stem_key(stem_nfc)
        if not stem_nfc or key in self.seen_stems:
            return False

        # Ensure unique 4 options
        try:
            options, correct_index = make_options(self.rng, correct, distractors)
        except AssertionError:
            return False

        # Validate balanced LaTeX delimiters
        for field_val in [stem_nfc, explanation, mnemonic, exam_trap_note, formula_or_key_fact, *options]:
            assert check_balanced_latex(field_val), f"Unbalanced LaTeX in {self.subject} U{unit_num}: {field_val[:120]}"

        seq = self.unit_counter.get(unit_num, 0) + 1
        self.unit_counter[unit_num] = seq
        subj_code = {"physics": "phy", "botany": "bot", "computer-science": "cs"}[self.subject]
        qid = f"{subj_code}-u{unit_num:02d}-{seq:04d}"
        assert qid not in self.seen_ids
        self.seen_ids.add(qid)
        self.seen_stems.add(key)

        item = {
            "id": qid,
            "subject": self.subject,
            "exam_section": exam_section,
            "track": [self.track],
            "domain": f"{unit_title}",
            "unit": f"Unit {unit_num}",
            "subtopic": nfc(subtopic),
            "difficulty": int(max(1, min(4, difficulty))),
            "type": qtype,
            "stem": stem_nfc,
            "options": options,
            "correct_index": correct_index,
            "explanation": nfc(explanation).strip(),
            "mnemonic": nfc(mnemonic).strip(),
            "exam_trap_note": nfc(exam_trap_note).strip(),
            "formula_or_key_fact": nfc(formula_or_key_fact).strip(),
            "citation": {
                "work_title": nfc(work_title),
                "locus": nfc(locus),
            },
            "tags": [nfc(t) for t in tags],
            "source_kind": source_kind,
            "license": LICENSE_ID,
        }
        if hi_hint:
            item["language_variants"] = {"hi": {"stem": nfc(f"{stem_nfc} ({hi_hint})")}}
        if list_a and list_b:
            item["list_a"] = [nfc(x) for x in list_a]
            item["list_b"] = [nfc(x) for x in list_b]
        if statements:
            item["statements"] = [nfc(x) for x in statements]

        self.unit_buckets.setdefault(unit_num, []).append(item)
        return True

    def unit_count(self, unit_num: int) -> int:
        return len(self.unit_buckets.get(unit_num, []))

    def write_all(
        self,
        title_en: str,
        title_hi: str,
        title_sa: str,
        exam_name: str,
        units_meta: List[dict],
        study_guides: List[dict],
        mnemonics: List[dict],
        cheatsheets: List[dict],
        unit_caps: Dict[int, int] = None,
    ) -> dict:
        out_dir = SUBJECTS_DIR / self.subject
        out_dir.mkdir(parents=True, exist_ok=True)
        subj_code = {"physics": "phy", "botany": "bot", "computer-science": "cs"}[self.subject]

        def balanced_sample(qs: List[dict], cap: int) -> List[dict]:
            if cap is None or len(qs) <= cap:
                return qs
            # Group by subtopic while preserving curated items (non-numerical) first
            buckets: Dict[str, List[dict]] = {}
            for q in qs:
                buckets.setdefault(q["subtopic"], []).append(q)
            for st in buckets:
                buckets[st].sort(key=lambda x: (0 if x["type"] != "numerical_mcq" else 1, x["id"]))
            selected: List[dict] = []
            keys = sorted(buckets.keys())
            pos = {k: 0 for k in keys}
            while len(selected) < cap:
                added_any = False
                for k in keys:
                    if pos[k] < len(buckets[k]):
                        selected.append(buckets[k][pos[k]])
                        pos[k] += 1
                        added_any = True
                        if len(selected) >= cap:
                            break
                if not added_any:
                    break
            return selected

        def write_json(path: pathlib.Path, obj: dict) -> int:
            raw = nfc(json.dumps(obj, ensure_ascii=False, separators=(",", ":")))
            path.write_text(raw, encoding="utf-8")
            return len(raw.encode("utf-8"))

        total_qs = 0
        total_bytes = 0
        manifest_units = []

        for um in units_meta:
            unum = um["number"]
            raw_qs = self.unit_buckets.get(unum, [])
            cap = unit_caps.get(unum) if unit_caps else None
            qs = balanced_sample(raw_qs, cap)
            for idx, q in enumerate(qs, 1):
                q["id"] = f"{subj_code}-u{unum:02d}-{idx:04d}"
            filename = f"unit-{unum:02d}.json"
            pack_obj = {
                "pack_id": f"{self.subject}-unit-{unum:02d}",
                "title": f"{title_en} — Unit {unum}: {um['title_en']}",
                "subject": self.subject,
                "unit": f"Unit {unum}",
                "unit_number": unum,
                "version": VERSION,
                "license": LICENSE_ID,
                "questions": qs,
            }
            nbytes = write_json(out_dir / filename, pack_obj)
            total_qs += len(qs)
            total_bytes += nbytes
            manifest_units.append({
                "number": unum,
                "code": f"Unit {unum}",
                "file": filename,
                "title_en": nfc(um["title_en"]),
                "title_hi": nfc(um["title_hi"]),
                "title_sa": nfc(um["title_sa"]),
                "question_count": len(qs),
                "bytes": nbytes,
                "subtopics": [nfc(st) for st in um["subtopics"]],
            })

        sg_bytes = write_json(out_dir / "study-guides.json", {
            "pack_id": f"{self.subject}-study-guides",
            "title": f"{title_en} — Unit Study Guides",
            "subject": self.subject,
            "version": VERSION,
            "license": LICENSE_ID,
            "guides": study_guides,
        })
        mn_bytes = write_json(out_dir / "mnemonics.json", {
            "pack_id": f"{self.subject}-mnemonics",
            "title": f"{title_en} — Mnemonic Vault",
            "subject": self.subject,
            "version": VERSION,
            "license": LICENSE_ID,
            "mnemonics": mnemonics,
        })
        cs_bytes = write_json(out_dir / "cheatsheets.json", {
            "pack_id": f"{self.subject}-cheatsheets",
            "title": f"{title_en} — A4 Print Cheat Sheets",
            "subject": self.subject,
            "version": VERSION,
            "license": LICENSE_ID,
            "cheatsheets": cheatsheets,
        })

        manifest = {
            "subject": self.subject,
            "title_en": nfc(title_en),
            "title_hi": nfc(title_hi),
            "title_sa": nfc(title_sa),
            "exam_name": nfc(exam_name),
            "track": self.track,
            "version": VERSION,
            "license": LICENSE_ID,
            "total_questions": total_qs,
            "total_bytes": total_bytes + sg_bytes + mn_bytes + cs_bytes,
            "study_guides_count": len(study_guides),
            "study_guides_bytes": sg_bytes,
            "mnemonics_count": len(mnemonics),
            "mnemonics_bytes": mn_bytes,
            "cheatsheets_count": len(cheatsheets),
            "cheatsheets_bytes": cs_bytes,
            "units": manifest_units,
        }
        write_json(out_dir / "manifest.json", manifest)
        return manifest
