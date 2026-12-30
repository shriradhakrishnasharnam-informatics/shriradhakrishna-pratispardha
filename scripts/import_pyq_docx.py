#!/usr/bin/env python3
# Shriradhakrishnasharnam Informatics — Shriradhakrishna Software Ecosystem
# Copyright (C) 2026 Shriradhakrishnasharnam Informatics
# Founder: B. R. Shriradhakrishnasharnam
# SPDX-License-Identifier: AGPL-3.0-or-later

"""
Lossless A-to-Z parser for Shriradhakrishna PYQ Compendium (.docx).
Handles all 9 sections / 41 papers including:
  - PhD descriptive papers (1.1-1.3)
  - Multi-line <w:br/> stems, options, explanations, other-options & mnemonics (re.DOTALL)
  - Alpha (A-E), Numeric (1-5, RPSC/STET PE), and Devanagari (क-घ, UPSC 2010/11) options
  - Both Inline Answer style (STET CS 2019-2025, PE 2024) and Key-Table + Solutions style
  - Solved-Guide style (UPSC CSAT 2020 Q.n [Tag] Official Answer: (x))
  - Rapid-Fire Exam-Analysis table (6.2)
  - Official key-error flags (*) and optional [Note: ...] caveats
"""

from __future__ import annotations

import json
import pathlib
import re
import sys
import zipfile
import xml.etree.ElementTree as ET
from typing import Any

ROOT = pathlib.Path(__file__).resolve().parent.parent
DEFAULT_DOCX = pathlib.Path(
    "/home/antigravity/upload/9b25053b-85c9-4441-b8a4-4c080c222ca5/Shriradhakrishna_PYQ_Compendium_v26.docx"
)
OUT_DIR = ROOT / "public" / "data" / "pyq"
NS = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"

SECTIONS_META = [
    {
        "id": "sec-1-phd",
        "num": 1,
        "slug": "phd-research",
        "group": "phd",
        "title_en": "PhD Research Methodology & Vidyavaridhi Entrance",
        "title_hi": "पीएच.डी. शोधप्रविधि एवं विद्यावारिधि प्रवेश परीक्षा",
        "title_sa": "विद्यावारिधि-शोधप्रविधि-प्रवेशपरीक्षाः",
        "subtitle_en": "3 Descriptive Papers (2011–2016) · Computer Application & Shodh Pravidhi",
    },
    {
        "id": "sec-2-uphesc",
        "num": 2,
        "slug": "uphesc",
        "group": "sanskrit",
        "title_en": "UPHESC Assistant Professor (GS & Sanskrit)",
        "title_hi": "UPHESC असिस्टेंट प्रोफेसर (GS व संस्कृत)",
        "title_sa": "UPHESC सहायक-आचार्य-परीक्षा (GS-संस्कृतम्)",
        "subtitle_en": "4 Papers · 280 Solved Qs · GS 2021 Shifts 1–2, Sanskrit 2025 & 2026",
    },
    {
        "id": "sec-3-upsc",
        "num": 3,
        "slug": "upsc",
        "group": "gs",
        "title_en": "UPSC Civil Services (Prelims) & EPFO APFC",
        "title_hi": "UPSC सिविल सेवा (प्रारम्भिक) एवं EPFO APFC",
        "title_sa": "UPSC-नागरिकसेवा-प्रारम्भिक-EPFO-परीक्षाः",
        "subtitle_en": "4 Papers · 450 Solved Qs · CSE GS 2010–11, CSAT 2020 & EPFO APFC 2026",
    },
    {
        "id": "sec-4-ugc-net",
        "num": 4,
        "slug": "ugc-net",
        "group": "sanskrit",
        "title_en": "UGC NET (June 2022) — Sanskrit Traditional (Code 73)",
        "title_hi": "UGC NET (जून २०२२) — पारम्परिक संस्कृत (कोड ७३)",
        "title_sa": "UGC NET (२०२२) — पारम्परिक-संस्कृतम् (कूट ७३)",
        "subtitle_en": "2 Papers · 150 Solved Qs · Paper 1 General & Paper 2 Code 73",
    },
    {
        "id": "sec-5-bpsc",
        "num": 5,
        "slug": "bpsc",
        "group": "bpsc",
        "title_en": "BPSC AEDO & Combined GS (Language, GS & Aptitude)",
        "title_hi": "BPSC AEDO एवं संयुक्त सामान्य अध्ययन",
        "title_sa": "BPSC-AEDO-संयुक्त-सामान्य-अध्ययनम्",
        "subtitle_en": "10 Papers · 950 Solved Qs · Language, GS 2025 & Official AEDO 2026",
    },
    {
        "id": "sec-6-stet-cs",
        "num": 6,
        "slug": "stet-cs",
        "group": "cs",
        "title_en": "Bihar STET — Computer Science (2019–2025)",
        "title_hi": "बिहार STET — कंप्यूटर साइंस (२०१९–२०२५)",
        "title_sa": "बिहार-STET — सङ्गणक-विज्ञानम् (२०१९–२०२५)",
        "subtitle_en": "9 Sets · 1,086 Qs + 14 Rapid-Fire Exam-Analysis Topics",
    },
    {
        "id": "sec-7-stet-pe",
        "num": 7,
        "slug": "stet-pe",
        "group": "pe",
        "title_en": "Bihar STET — Physical Education (Paper I, Code 132)",
        "title_hi": "बिहार STET — शारीरिक शिक्षा (पेपर I, कोड १३२)",
        "title_sa": "बिहार-STET — शारीरिक-शिक्षा (कूट १३२)",
        "subtitle_en": "1 Full Paper · 150 Solved Qs · May 2024 Shift 1 with Official Key Flags",
    },
    {
        "id": "sec-8-uppsc",
        "num": 8,
        "slug": "uppsc",
        "group": "gs",
        "title_en": "UPPSC PCS (Prelims) — GS I & CSAT II",
        "title_hi": "UPPSC PCS (प्रारम्भिक) — GS I एवं CSAT II",
        "title_sa": "UPPSC-PCS-प्रारम्भिकः — GS-I तथा CSAT-II",
        "subtitle_en": "4 Papers · 500 Solved Qs · PCS Pre 2024 & 2026",
    },
    {
        "id": "sec-9-state-psc",
        "num": 9,
        "slug": "state-psc-ap",
        "group": "sanskrit",
        "title_en": "State PSC Assistant Professor (HPSC & RPSC — Sanskrit)",
        "title_hi": "राज्य PSC असिस्टेंट प्रोफेसर (HPSC एवं RPSC — संस्कृत)",
        "title_sa": "राज्य-PSC सहायक-आचार्य-परीक्षा (HPSC / RPSC)",
        "subtitle_en": "4 Papers · 500 Solved Qs · HPSC Sanskrit, RPSC Darshan I/II & Raj. GS III",
    },
]

DEV_TO_ALPHA = {"क": "A", "ख": "B", "ग": "C", "घ": "D", "ङ": "E"}
NUM_TO_ALPHA = {"1": "A", "2": "B", "3": "C", "4": "D", "5": "E"}

NAV_NOISE_RE = re.compile(
    r"↑\s*Back to Contents.*$|↑\s*Section\s+\d+\s+Top.*$|↓\s*Jump to Answer Key.*$|↑\s*Back to .*Questions.*$",
    re.I | re.S,
)
PAPER_HEAD_RE = re.compile(r"^(\d+)\.(\d+)\s+(.+)$", re.S)
Q_START_RE = re.compile(r"^Q\.?\s*(\d+)\s*[\.\):\-]\s*(.*)$", re.S)
CSAT_Q_RE = re.compile(
    r"^Q\.?\s*(\d+)\s*(?:\[\s*([^\]]+)\s*\])?\s*Official\s+Answer\s*:\s*\(?\s*([A-Ea-e1-5])\s*\)?\s*(\*)?(.*)$",
    re.I | re.S,
)
SOL_START_RE = re.compile(
    r"^(?:Sol(?:ution)?|Ans(?:wer)?)\.?\s*(\d+)\s*(?:\[\s*([^\]]+)\s*\])?\s*:?\s*(.*)$",
    re.I | re.S,
)
INLINE_ANS_RE = re.compile(
    r"^Answer\s*:\s*\(\s*([A-Ea-e1-5कखगघ])\s*\)(\s*\*)?\s*(?:\[\s*([^\]]+)\s*\])?\s*(?:[—\-–:]+\s*(.*))?$",
    re.I | re.S,
)
OTHER_OPT_RE = re.compile(
    r"^(?:Other Options?(?:\s+Explained)?|अन्य\s+विकल्प(?:\s*/\s*शास्त्रीय\s+टिप्पणी|\s*\(Other Options\)|\s+विश्लेषण)?|अन्य-विकल्प\s*विश्लेषण)\s*:\s*(.*)$",
    re.I | re.S,
)
TRICK_RE = re.compile(
    r"^(?:Trick\s*/\s*(?:Mnemonic|Shortcut)|ट्रिक\s*/\s*(?:Mnemonic|Shortcut)|Mnemonic(?:\s*/\s*Trick)?|Shortcut(?:\s*/\s*Trick)?|याद\s+रखने\s+की\s+ट्रिक|Memory\s+Tip)\s*:\s*(.*)$",
    re.I | re.S,
)
PART_HEAD_RE = re.compile(
    r"^(?:Part\s+[IVX\d]+|Section\s+[A-Z\d]+|खण्ड\s*[क-घ\d]+|भाग\s*[क-घ\d]+|Directions?|निर्देश|Passage|गद्यांश)\b",
    re.I,
)
# Token matcher for (A), (a), (1), (क) style options
OPT_TOKEN_RE = re.compile(r"\(\s*([A-Ea-e1-5कखगघ])\s*\)")


def norm_label(tok: str) -> str:
    t = tok.strip()
    if t in DEV_TO_ALPHA:
        return DEV_TO_ALPHA[t]
    if t in NUM_TO_ALPHA:
        return NUM_TO_ALPHA[t]
    return t.upper()


def clean_text(s: str) -> str:
    if not s:
        return ""
    s = s.replace("\u200b", "").replace("\u200c", "").replace("\ufeff", "")
    s = re.sub(r"\s*↑\s*Back to Contents.*$", "", s, flags=re.S)
    s = re.sub(r"\s*↓\s*Jump to Answer Key.*$", "", s, flags=re.S)
    s = re.sub(r"\bShri[\s\-]+Radha[\s\-]*Krishna\b", "Shriradhakrishna", s, flags=re.I)
    s = re.sub(r"श्री[\s\-]+राधा[\s\-]+कृष्ण", "श्रीराधाकृष्ण", s)
    s = s.replace("राधा-कृष्ण", "राधाकृष्ण")
    return s.strip()


def extract_body_items(docx_path: pathlib.Path) -> list[tuple[str, str, Any]]:
    with zipfile.ZipFile(docx_path) as z:
        root = ET.fromstring(z.read("word/document.xml"))
    body = root.find(NS + "body")

    def ptext(el: ET.Element) -> str:
        parts = []
        for node in el.iter():
            if node.tag == NS + "t" and node.text:
                parts.append(node.text)
            elif node.tag == NS + "br":
                parts.append("\n")
        return clean_text("".join(parts))

    items: list[tuple[str, str, Any]] = []
    for ch in body:
        tag = ch.tag.split("}")[-1]
        if tag == "p":
            s = ptext(ch)
            p_style = ch.find(f"{NS}pPr/{NS}pStyle")
            st = p_style.get(NS + "val") if p_style is not None else ""
            if s:
                items.append(("p", st, s))
        elif tag == "tbl":
            rows = []
            for tr in ch.findall(NS + "tr"):
                cells = [ptext(tc) for tc in tr.findall(NS + "tc")]
                if any(cells):
                    rows.append(cells)
            if rows:
                items.append(("tbl", "", rows))
    return items


def parse_options_line(line: str) -> list[dict[str, str]]:
    """Parse '(A) ... (B) ...', '(1) ... (2) ...', or '(क) ... (ख) ...' sequentially."""
    hits = list(OPT_TOKEN_RE.finditer(line))
    if len(hits) < 2:
        return []
    # Match sequential A->B->C->D(->E) regardless of style (alpha/numeric/dev)
    first_idx = -1
    for i, m in enumerate(hits):
        if norm_label(m.group(1)) == "A" and m.start() <= 3:
            first_idx = i
            break
    if first_idx < 0:
        return []
    # Ensure consistent family (alpha vs numeric vs dev)
    first_tok = hits[first_idx].group(1)
    if first_tok in DEV_TO_ALPHA:
        fam = "dev"
    elif first_tok in NUM_TO_ALPHA:
        fam = "num"
    else:
        fam = "alpha"

    def in_fam(tok: str) -> bool:
        if fam == "dev":
            return tok in DEV_TO_ALPHA
        if fam == "num":
            return tok in NUM_TO_ALPHA
        return tok.isalpha() and tok.upper() in "ABCDE"

    selected = []
    expected_ord = ord("A")
    for m in hits[first_idx:]:
        tok = m.group(1)
        if not in_fam(tok):
            continue
        nl = norm_label(tok)
        if ord(nl) == expected_ord and expected_ord <= ord("E"):
            selected.append(m)
            expected_ord += 1
    if len(selected) < 2:
        return []
    opts = []
    for i, m in enumerate(selected):
        start = m.end()
        end = selected[i + 1].start() if i + 1 < len(selected) else len(line)
        txt = line[start:end].strip()
        opts.append({"label": norm_label(m.group(1)), "text": txt})
    return opts


def parse_answer_key_table(rows: list[list[str]]) -> dict[int, tuple[str, bool, str]]:
    """Extract {q_num: (norm_letter, key_flag, note)} from DOCX answer key grid tables."""
    keys: dict[int, tuple[str, bool, str]] = {}
    for row in rows:
        for cell in row:
            for m in re.finditer(
                r"\b(?:Q\.?\s*)?(\d{1,3})\s*[\.:\-\s]\s*\(?\s*([A-Ea-e1-5कखगघ])\s*\)?\s*(\*)?",
                cell,
            ):
                qnum = int(m.group(1))
                raw_ans = m.group(2)
                ans = norm_label(raw_ans)
                flag = bool(m.group(3))
                keys[qnum] = (ans, flag, raw_ans)
    return keys


def infer_meta_fields(code: str, title: str, meta_line: str) -> dict[str, Any]:
    low = f"{title} {meta_line}"
    year_m = re.search(r"\b(20\d{2})\b", low)
    year = int(year_m.group(1)) if year_m else None
    neg = 0.0
    if re.search(r"1\s*/\s*3|0\.33|one[- ]third", low, re.I):
        neg = 0.33
    elif re.search(r"0\.25|1\s*/\s*4|one[- ]fourth", low, re.I):
        neg = 0.25
    elif re.search(r"0\.5|1\s*/\s*2", low, re.I):
        neg = 0.5
    mins = 120
    hr_m = re.search(r"(\d+(?:\.\d+)?)\s*(?:Hour|Hr)", low, re.I)
    if hr_m:
        mins = int(round(float(hr_m.group(1)) * 60))
    else:
        tm = re.search(r"(\d+)\s*min", low, re.I)
        if tm:
            mins = int(tm.group(1))
    marks_m = re.search(r"Max\.?\s*Marks?\s*:\s*(\d+)", low, re.I)
    max_marks = int(marks_m.group(1)) if marks_m else None
    return {"year": year, "negativeMark": neg, "durationMins": mins, "maxMarks": max_marks}


def is_skip_nav(s: str) -> bool:
    if not s:
        return True
    stripped = NAV_NOISE_RE.sub("", s).strip()
    if not stripped:
        return True
    if stripped.startswith("— End of Consolidated PYQ Compendium"):
        return True
    if stripped.startswith("Note: Entries marked with * indicate"):
        return True
    return False


def parse_csat_solved_guide(code: str, title: str, sec_num: int, slice_items: list[tuple[str, str, Any]]) -> dict[str, Any]:
    """Specialized parser for UPSC CSE 2020 CSAT Solved Guide (3.3)."""
    meta_line = slice_items[0][2] if slice_items and slice_items[0][0] == "p" else ""
    answer_key: dict[int, tuple[str, bool, str]] = {}
    questions: list[dict[str, Any]] = []
    cur: dict[str, Any] | None = None
    last_field = "stem"
    in_sols = False

    for t, st, val in slice_items[1:]:
        if t == "tbl":
            if not in_sols:
                answer_key.update(parse_answer_key_table(val))
            elif cur is not None:
                flat = "\n".join(" | ".join(c for c in r if c) for r in val)
                cur["explanation"] = (cur["explanation"] + "\n" + flat).strip()
            continue
        if is_skip_nav(val):
            continue
        if st == "Heading3":
            if "solution" in val.lower():
                in_sols = True
            continue
        if not in_sols:
            continue

        qm = CSAT_Q_RE.match(val)
        if qm:
            if cur is not None:
                questions.append(cur)
            qnum = int(qm.group(1))
            tag = (qm.group(2) or "").strip()
            ans = norm_label(qm.group(3))
            flag = bool(qm.group(4))
            cur = {
                "num": qnum,
                "part": tag or None,
                "stem": "",
                "options": [],
                "answer": ans,
                "keyFlag": flag,
                "explanation": "",
                "otherOptions": "",
                "mnemonic": "",
            }
            last_field = "stem"
            continue

        if cur is None:
            continue

        if val.startswith("Question Summary:"):
            cur["stem"] = val[len("Question Summary:"):].strip()
            last_field = "stem"
        elif val.startswith("Solution:"):
            cur["explanation"] = val[len("Solution:"):].strip()
            last_field = "explanation"
        else:
            om = OTHER_OPT_RE.match(val)
            tm = TRICK_RE.match(val)
            if om:
                cur["otherOptions"] = om.group(1).strip()
                last_field = "otherOptions"
            elif tm:
                cur["mnemonic"] = tm.group(1).strip()
                last_field = "mnemonic"
            else:
                if last_field == "stem":
                    cur["stem"] = (cur["stem"] + "\n" + val).strip()
                elif last_field == "explanation":
                    cur["explanation"] = (cur["explanation"] + "\n" + val).strip()
                elif last_field == "otherOptions":
                    cur["otherOptions"] = (cur["otherOptions"] + "\n" + val).strip()
                elif last_field == "mnemonic":
                    cur["mnemonic"] = (cur["mnemonic"] + "\n" + val).strip()

    if cur is not None:
        questions.append(cur)

    for q in questions:
        if not q.get("answer") and q["num"] in answer_key:
            q["answer"] = answer_key[q["num"]][0]
        if not q.get("keyFlag"):
            q.pop("keyFlag", None)
        for k in ("part", "otherOptions", "mnemonic", "explanation"):
            if not q.get(k):
                q.pop(k, None)

    meta = infer_meta_fields(code, title, meta_line)
    return {
        "id": f"pyq-{code.replace('.', '-')}",
        "code": code,
        "section": sec_num,
        "kind": "solved_guide",
        "title": title,
        "meta": meta_line,
        **meta,
        "questionCount": len(questions),
        "answeredCount": sum(1 for q in questions if q.get("answer")),
        "explainedCount": sum(1 for q in questions if q.get("explanation")),
        "otherOptionsCount": sum(1 for q in questions if q.get("otherOptions")),
        "mnemonicCount": sum(1 for q in questions if q.get("mnemonic")),
        "flaggedCount": sum(1 for q in questions if q.get("keyFlag")),
        "questions": questions,
    }


def parse_objective_paper(code: str, title: str, sec_num: int, slice_items: list[tuple[str, str, Any]]) -> dict[str, Any]:
    if code == "3.3":
        return parse_csat_solved_guide(code, title, sec_num, slice_items)

    meta_line = ""
    start_idx = 0
    if slice_items and slice_items[0][0] == "p" and slice_items[0][1] != "Heading3":
        cand = slice_items[0][2]
        if any(k in cand for k in ("Code:", "Time:", "Marks", "Exam Date:", "Sitting", "Shift", "Questions", "Haryana", "Rajasthan", "Part-A", "Bilingual", "उत्तर", "Solved", "प्रश्न")):
            meta_line = cand
            start_idx = 1

    questions_items = []
    answer_key: dict[int, tuple[str, bool, str]] = {}
    solutions_items = []
    mode = "questions"

    for t, st, val in slice_items[start_idx:]:
        if t == "p" and st == "Heading3":
            low = val.lower()
            if "answer key" in low or "उत्तरमाला" in low:
                mode = "key"
                continue
            if any(k in low for k in ("explanation", "solution", "व्याख्यात्मक", "चरणबद्ध", "option-by-option", "संकेत")):
                mode = "solutions"
                continue
        if mode == "questions":
            questions_items.append((t, st, val))
        elif mode == "key":
            if t == "tbl":
                answer_key.update(parse_answer_key_table(val))
            elif t == "p" and SOL_START_RE.match(val) and val.lower().startswith(("sol", "ans")):
                mode = "solutions"
                solutions_items.append((t, st, val))
        else:
            solutions_items.append((t, st, val))

    questions: list[dict[str, Any]] = []
    q_by_num: dict[int, dict[str, Any]] = {}
    current_part = ""
    current_passage: str | None = None
    current_q: dict[str, Any] | None = None
    last_field = "stem"

    def flush_q():
        nonlocal current_q
        if current_q is not None:
            questions.append(current_q)
            q_by_num[current_q["num"]] = current_q
            current_q = None

    for t, st, val in questions_items:
        if t == "tbl":
            if current_q is not None:
                # Table right after completed question with options/answer is likely passage for next Qs
                if current_q["answer"] or (current_q["options"] and len(val) >= 1 and len(val[0]) == 1 and len(val[0][0]) > 40):
                    flush_q()
                    current_passage = val[0][0]
                else:
                    current_q.setdefault("tables", []).append(val)
            else:
                flat = "\n".join(" | ".join(c for c in r if c) for r in val)
                if len(val) == 1 and len(val[0]) == 1:
                    current_passage = val[0][0]
                elif flat.strip():
                    current_passage = (current_passage + "\n" if current_passage else "") + flat
            continue

        if is_skip_nav(val):
            continue

        qm = Q_START_RE.match(val)
        if qm:
            flush_q()
            qnum = int(qm.group(1))
            rest = qm.group(2).strip()
            current_q = {
                "num": qnum,
                "stem": rest,
                "options": [],
                "answer": "",
                "keyFlag": False,
                "explanation": "",
                "otherOptions": "",
                "mnemonic": "",
                "part": current_part or None,
                "passage": current_passage if (current_passage and len(current_passage) > 35) else None,
            }
            last_field = "stem"
            continue

        if current_q is None:
            if len(val) < 130 and PART_HEAD_RE.match(val):
                current_part = val
                if re.match(r"^(?:Part|Section|खण्ड|भाग)\b", val, re.I):
                    current_passage = None
            elif "↑" not in val and len(val) > 25:
                current_passage = val
            continue

        am = INLINE_ANS_RE.match(val)
        if am:
            current_q["answer"] = norm_label(am.group(1))
            if am.group(2):
                current_q["keyFlag"] = True
            note = (am.group(3) or "").strip()
            body = (am.group(4) or "").strip()
            if note and body:
                current_q["explanation"] = f"[{note}] {body}"
            elif note:
                current_q["explanation"] = f"[{note}]"
            elif body:
                current_q["explanation"] = body
            last_field = "explanation"
            continue

        om = OTHER_OPT_RE.match(val)
        if om:
            current_q["otherOptions"] = (
                (current_q["otherOptions"] + "\n" if current_q["otherOptions"] else "") + om.group(1).strip()
            )
            last_field = "otherOptions"
            continue

        tm = TRICK_RE.match(val)
        if tm:
            current_q["mnemonic"] = (
                (current_q["mnemonic"] + "\n" if current_q["mnemonic"] else "") + tm.group(1).strip()
            )
            last_field = "mnemonic"
            continue

        if re.match(r"^(?:Part\s+[IVX\d]+|खण्ड\s*[क-घ\d]+|भाग\s*[क-घ\d]+)\s*[:—\-]", val, re.I) and current_q["options"]:
            flush_q()
            current_part = val
            current_passage = None
            continue

        if not current_q["options"]:
            parsed_opts = parse_options_line(val)
            if parsed_opts:
                current_q["options"] = parsed_opts
                last_field = "options"
                continue

        single_opt = re.match(r"^\(\s*([A-Ea-e1-5कखगघ])\s*\)\s+(.+)$", val, re.S)
        if single_opt and last_field in ("stem", "options") and len(current_q["options"]) < 5:
            lbl = norm_label(single_opt.group(1))
            expected = chr(ord("A") + len(current_q["options"]))
            if lbl == expected:
                current_q["options"].append({"label": lbl, "text": single_opt.group(2).strip()})
                last_field = "options"
                continue

        if (current_q["answer"] or current_q["options"]) and PART_HEAD_RE.match(val) and len(val) > 15:
            flush_q()
            if re.match(r"^(?:Part|Section|खण्ड|भाग)\b", val, re.I):
                current_part = val
                current_passage = None
            else:
                current_passage = val
            continue

        if last_field == "stem":
            current_q["stem"] = (current_q["stem"] + "\n" + val).strip()
        elif last_field == "explanation":
            current_q["explanation"] = (current_q["explanation"] + "\n" + val).strip()
        elif last_field == "otherOptions":
            current_q["otherOptions"] = (current_q["otherOptions"] + "\n" + val).strip()
        elif last_field == "mnemonic":
            current_q["mnemonic"] = (current_q["mnemonic"] + "\n" + val).strip()
        elif last_field == "options" and current_q["options"]:
            if len(val) < 120 and not PART_HEAD_RE.match(val):
                current_q["options"][-1]["text"] += " " + val
            else:
                flush_q()
                current_passage = val

    flush_q()

    # Apply Answer Key table entries
    for qnum, (ans, flag, _raw) in answer_key.items():
        if qnum in q_by_num:
            if not q_by_num[qnum]["answer"]:
                q_by_num[qnum]["answer"] = ans
            if flag:
                q_by_num[qnum]["keyFlag"] = True

    # Parse separate Solutions section (Style B)
    cur_sol_q: dict[str, Any] | None = None
    sol_field = "explanation"
    for t, st, val in solutions_items:
        if t == "tbl":
            if cur_sol_q is not None:
                flat = "\n".join(" | ".join(c for c in r if c) for r in val)
                cur_sol_q["explanation"] = (cur_sol_q["explanation"] + "\n" + flat).strip()
            continue
        if is_skip_nav(val):
            continue

        sm = SOL_START_RE.match(val)
        if sm and val.lower().startswith(("sol", "ans")):
            qnum = int(sm.group(1))
            ans_tok = (sm.group(2) or "").strip()
            body_txt = sm.group(3).strip()
            if qnum in q_by_num:
                cur_sol_q = q_by_num[qnum]
                if ans_tok:
                    ans_m = re.match(r"^\(?\s*([A-Ea-e1-5कखगघ])\s*\)?\s*(\*)?$", ans_tok)
                    if ans_m:
                        if not cur_sol_q["answer"]:
                            cur_sol_q["answer"] = norm_label(ans_m.group(1))
                        if ans_m.group(2):
                            cur_sol_q["keyFlag"] = True
                    elif not cur_sol_q["answer"]:
                        cur_sol_q["answerNote"] = ans_tok
                if body_txt:
                    cur_sol_q["explanation"] = (
                        (cur_sol_q["explanation"] + "\n" if cur_sol_q["explanation"] else "") + body_txt
                    )
                sol_field = "explanation"
            else:
                cur_sol_q = None
            continue

        # Support UPSC 2010/2011 Hindi explanation format: 'संकेत 1: ...' or '1. (क) ...'
        if sec_num == 3 and code in ("3.1", "3.2"):
            sm_hi = re.match(r"^संकेत\s+(\d{1,3})\s*[:\-–]\s*(.*)$", val, re.S)
            if sm_hi and int(sm_hi.group(1)) in q_by_num:
                cur_sol_q = q_by_num[int(sm_hi.group(1))]
                if sm_hi.group(2):
                    cur_sol_q["explanation"] = sm_hi.group(2).strip()
                sol_field = "explanation"
                continue
            um = re.match(r"^(\d{1,3})\s*[\.\)]\s*(?:\(\s*([A-Ea-e1-5कखगघ])\s*\))?\s*(.*)$", val, re.S)
            if um and int(um.group(1)) in q_by_num:
                cur_sol_q = q_by_num[int(um.group(1))]
                if um.group(2) and not cur_sol_q["answer"]:
                    cur_sol_q["answer"] = norm_label(um.group(2))
                if um.group(3):
                    cur_sol_q["explanation"] = um.group(3).strip()
                sol_field = "explanation"
                continue

        if cur_sol_q is None:
            continue

        om = OTHER_OPT_RE.match(val)
        if om:
            cur_sol_q["otherOptions"] = (
                (cur_sol_q["otherOptions"] + "\n" if cur_sol_q["otherOptions"] else "") + om.group(1).strip()
            )
            sol_field = "otherOptions"
            continue

        tm = TRICK_RE.match(val)
        if tm:
            cur_sol_q["mnemonic"] = (
                (cur_sol_q["mnemonic"] + "\n" if cur_sol_q["mnemonic"] else "") + tm.group(1).strip()
            )
            sol_field = "mnemonic"
            continue

        if sol_field == "explanation":
            cur_sol_q["explanation"] = (cur_sol_q["explanation"] + "\n" + val).strip()
        elif sol_field == "otherOptions":
            cur_sol_q["otherOptions"] = (cur_sol_q["otherOptions"] + "\n" + val).strip()
        elif sol_field == "mnemonic":
            cur_sol_q["mnemonic"] = (cur_sol_q["mnemonic"] + "\n" + val).strip()

    passage_map: dict[str, str] = {}
    passage_rev: dict[str, str] = {}
    for q in questions:
        p = q.pop("passage", None)
        if p:
            if p not in passage_rev:
                pid = f"p{len(passage_map) + 1}"
                passage_rev[p] = pid
                passage_map[pid] = p
            q["passageId"] = passage_rev[p]
        for opt_k in ("part", "otherOptions", "mnemonic", "explanation"):
            if not q.get(opt_k):
                q.pop(opt_k, None)
        if not q.get("keyFlag"):
            q.pop("keyFlag", None)

    meta = infer_meta_fields(code, title, meta_line)
    out: dict[str, Any] = {
        "id": f"pyq-{code.replace('.', '-')}",
        "code": code,
        "section": sec_num,
        "kind": "objective",
        "title": title,
        "meta": meta_line,
        **meta,
        "questionCount": len(questions),
        "answeredCount": sum(1 for q in questions if q.get("answer")),
        "explainedCount": sum(1 for q in questions if q.get("explanation")),
        "otherOptionsCount": sum(1 for q in questions if q.get("otherOptions")),
        "mnemonicCount": sum(1 for q in questions if q.get("mnemonic")),
        "flaggedCount": sum(1 for q in questions if q.get("keyFlag")),
    }
    if passage_map:
        out["passages"] = passage_map
    out["questions"] = questions
    return out


def parse_descriptive_or_notes(code: str, title: str, sec_num: int, slice_items: list[tuple[str, str, Any]]) -> dict[str, Any]:
    blocks = []
    meta_line = ""
    for i, (t, st, val) in enumerate(slice_items):
        if t == "tbl":
            blocks.append({"type": "table", "rows": val})
        else:
            if is_skip_nav(val):
                continue
            if i == 0 and any(k in val for k in ("Marks", "Notes", "Topics", "Time", "Hour", "Questions")):
                meta_line = val
                continue
            blocks.append({"type": "heading" if st == "Heading3" else "p", "text": val})
    kind = "notes" if code == "6.2" else "descriptive"
    note_count = 0
    if kind == "notes":
        for b in blocks:
            if b["type"] == "table" and len(b["rows"]) > 1:
                note_count += len(b["rows"]) - 1
    meta = infer_meta_fields(code, title, meta_line)
    return {
        "id": f"pyq-{code.replace('.', '-')}",
        "code": code,
        "section": sec_num,
        "kind": kind,
        "title": title,
        "meta": meta_line,
        **meta,
        "questionCount": note_count if kind == "notes" else sum(1 for b in blocks if b["type"] == "p" and re.match(r"^(?:Q\.?\s*)?\d+[\.\)]", b["text"])),
        "blocks": blocks,
    }


def main():
    docx_path = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else DEFAULT_DOCX
    items = extract_body_items(docx_path)

    boundaries: list[tuple[int, int, str, str]] = []
    for idx, (t, st, val) in enumerate(items):
        if t == "p" and st == "Heading2":
            m = PAPER_HEAD_RE.match(val)
            if m:
                boundaries.append((idx, int(m.group(1)), f"{m.group(1)}.{m.group(2)}", m.group(3).strip()))

    papers_by_sec: dict[int, list[dict[str, Any]]] = {s["num"]: [] for s in SECTIONS_META}
    for bi, (start_i, sec_num, code, title) in enumerate(boundaries):
        end_i = boundaries[bi + 1][0] if bi + 1 < len(boundaries) else len(items)
        raw_slice = items[start_i + 1 : end_i]
        cleaned_slice = []
        for t, st, val in raw_slice:
            if t == "p" and st == "Heading1":
                break
            if t == "tbl" and len(val) == 1 and len(val[0]) == 1 and val[0][0].startswith("SECTION 9:"):
                break
            cleaned_slice.append((t, st, val))

        if sec_num == 1 or code == "6.2":
            paper = parse_descriptive_or_notes(code, title, sec_num, cleaned_slice)
        else:
            paper = parse_objective_paper(code, title, sec_num, cleaned_slice)
        papers_by_sec[sec_num].append(paper)

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    index_sections = []
    totals = dict(q=0, ans=0, exp=0, other=0, mnem=0, flag=0)

    for sec in SECTIONS_META:
        snum = sec["num"]
        papers = papers_by_sec[snum]
        sec_file = f"{sec['id']}.json"
        payload = {
            "license": "original-shriradhakrishna-agplv3",
            "source": "Shriradhakrishnasharnam Publications — Consolidated PYQ Compendium v26",
            "section": sec,
            "papers": papers,
        }
        out_path = OUT_DIR / sec_file
        out_path.write_text(json.dumps(payload, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")

        sec_summaries = []
        for p in papers:
            sec_summaries.append({
                "id": p["id"],
                "code": p["code"],
                "kind": p["kind"],
                "title": p["title"],
                "meta": p.get("meta", ""),
                "year": p.get("year"),
                "durationMins": p.get("durationMins", 120),
                "negativeMark": p.get("negativeMark", 0),
                "maxMarks": p.get("maxMarks"),
                "questionCount": p.get("questionCount", 0),
                "answeredCount": p.get("answeredCount", 0),
                "explainedCount": p.get("explainedCount", 0),
                "otherOptionsCount": p.get("otherOptionsCount", 0),
                "mnemonicCount": p.get("mnemonicCount", 0),
                "flaggedCount": p.get("flaggedCount", 0),
            })
            if p["kind"] in ("objective", "solved_guide"):
                totals["q"] += p["questionCount"]
                totals["ans"] += p["answeredCount"]
                totals["exp"] += p["explainedCount"]
                totals["other"] += p["otherOptionsCount"]
                totals["mnem"] += p["mnemonicCount"]
                totals["flag"] += p["flaggedCount"]

        size_kb = out_path.stat().st_size / 1024
        print(f"SEC {snum} ({sec_file}, {size_kb:6.1f} KB): {len(papers)} papers")
        for p in papers:
            if p["kind"] in ("objective", "solved_guide"):
                print(
                    f"   {p['code']:4s} [{p['kind'][:4]}] Q={p['questionCount']:3d}  Ans={p['answeredCount']:3d}  "
                    f"Exp={p['explainedCount']:3d}  Other={p['otherOptionsCount']:3d}  "
                    f"Mnem={p['mnemonicCount']:3d}  Flag={p['flaggedCount']:2d}  | {p['title'][:52]}"
                )
            else:
                print(f"   {p['code']:4s} [{p['kind'][:4]}] blocks={len(p.get('blocks', [])):2d} topics={p['questionCount']:2d} | {p['title'][:52]}")

        index_sections.append({
            **sec,
            "file": sec_file,
            "paperCount": len(papers),
            "questionCount": sum(p.get("questionCount", 0) for p in papers),
            "sizeKB": round(size_kb, 1),
            "papers": sec_summaries,
        })

    index_payload = {
        "license": "original-shriradhakrishna-agplv3",
        "edition": "v26",
        "totalSections": len(index_sections),
        "totalPapers": sum(s["paperCount"] for s in index_sections),
        "totalObjectiveQuestions": totals["q"],
        "totalAnswered": totals["ans"],
        "totalExplained": totals["exp"],
        "totalOtherOptions": totals["other"],
        "totalMnemonics": totals["mnem"],
        "totalFlagged": totals["flag"],
        "sections": index_sections,
    }
    (OUT_DIR / "index.json").write_text(json.dumps(index_payload, ensure_ascii=False, indent=2), encoding="utf-8")
    print(
        f"\nTOTAL OBJECTIVE/GUIDED: {totals['q']} Qs | Ans={totals['ans']} | Exp={totals['exp']} | "
        f"OtherOpts={totals['other']} | Mnemonics={totals['mnem']} | Flags={totals['flag']}"
    )


if __name__ == "__main__":
    main()
