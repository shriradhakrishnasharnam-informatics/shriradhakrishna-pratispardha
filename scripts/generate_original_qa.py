#!/usr/bin/env python3
# Shriradhakrishnasharnam Informatics — Shriradhakrishna Software Ecosystem
# Copyright (C) 2026 Shriradhakrishnasharnam Informatics
# Founder: B. R. Shriradhakrishnasharnam
# SPDX-License-Identifier: AGPL-3.0-or-later

"""Deterministically generate original, citation-linked question packs from a local
clone of shriradhakrishnasharnam/sanskrit-sahitya (supports both flat {title, data}
and nested {sections} book JSON schemas, plus reference/ashtadhyayi.json, chhanda.json)."""

import argparse
import hashlib
import json
import pathlib
import random
import re
import unicodedata


def det_id(prefix: str, text: str) -> str:
    h = hashlib.sha256(unicodedata.normalize("NFC", text).encode("utf-8")).hexdigest()[:10]
    return f"{prefix}-{h}"


def load_book_entries(path: pathlib.Path):
    obj = json.loads(path.read_text(encoding="utf-8"))
    title = obj.get("title") or path.stem
    entries = []
    if isinstance(obj.get("data"), list):
        for row in obj["data"]:
            v = str(row.get("v") or row.get("text") or "").strip()
            n = str(row.get("n") or row.get("verse") or "").strip()
            if len(v) >= 24:
                entries.append((n, v))
    elif isinstance(obj.get("sections"), list):
        for sec in obj["sections"]:
            for row in sec.get("entries", []):
                v = str(row.get("v") or row.get("text") or "").strip()
                n = f"{sec.get('name', '')} {row.get('n', '')}".strip()
                if len(v) >= 24:
                    entries.append((n, v))
    return title, entries


def main():
    ap = argparse.ArgumentParser(description="Generate original citation-linked Q&A packs from sanskrit-sahitya")
    ap.add_argument("--corpus", type=pathlib.Path, required=True, help="Path to local sanskrit-sahitya clone")
    ap.add_argument("--out", type=pathlib.Path, default=pathlib.Path("public/data/generated-corpus-qa.json"))
    ap.add_argument("--max-per-book", type=int, default=8)
    ap.add_argument("--seed", type=int, default=2026)
    args = ap.parse_args()

    rng = random.Random(args.seed)
    books_dir = args.corpus / "books"
    if not books_dir.is_dir():
        raise SystemExit(f"[FAIL] books/ directory not found in {args.corpus}")

    book_files = sorted(books_dir.glob("*.json"))
    titles = []
    parsed_books = []
    for bf in book_files:
        try:
            title, entries = load_book_entries(bf)
            if entries:
                titles.append((bf.stem, title))
                parsed_books.append((bf.stem, title, entries))
        except Exception:
            continue

    questions = []
    seen = set()

    for bid, title, entries in parsed_books:
        sample = entries[: min(len(entries), args.max_per_book)]
        for locus, verse in sample:
            snippet = re.split(r"[।॥]", verse)[0].strip()
            if len(snippet) < 16:
                continue
            stem = f"निम्नलिखितं वाक्यं/पङ्क्तिः कस्मात् ग्रन्थात् उद्धृता? — «{snippet}।»"
            if stem in seen:
                continue
            seen.add(stem)
            distractors = [t for id2, t in titles if id2 != bid]
            if len(distractors) < 3:
                continue
            opts = [title] + rng.sample(distractors, 3)
            rng.shuffle(opts)
            questions.append({
                "id": det_id("corp-pk", f"{bid}:{locus}:{snippet}"),
                "track": ["net-73", "net-25", "ap-sanskrit", "tgt-pgt"],
                "domain": "sahitya-kavya",
                "unit": "पङ्क्ति-परीक्षा",
                "subtopic": title,
                "difficulty": 2,
                "type": "pangkti",
                "stem": stem,
                "options": opts,
                "correct_index": opts.index(title),
                "explanation": f"उपर्युक्ता पङ्क्तिः '{title}' ({bid}) ग्रन्थस्य {locus or 'पाठ'} भागात् संगृहीता अस्ति।",
                "citation": {
                    "book_id": bid,
                    "work_title": title,
                    "locus": locus or "1",
                    "excerpt_sa": verse[:200],
                },
                "tags": ["corpus_generated", "pangkti", bid],
                "source_kind": "corpus_generated",
                "license": "original-shriradhakrishna-agplv3",
            })

    # Optional Aṣṭādhyāyī sūtra recognition questions
    sutra_path = args.corpus / "reference" / "ashtadhyayi.json"
    if sutra_path.is_file():
        sdata = json.loads(sutra_path.read_text(encoding="utf-8")).get("data", {})
        items = list(sdata.items())
        for num, text in items[:40]:
            stem = f"पाणिनीय-अष्टाध्यायीसूत्रम् «{text}» कस्मिन् सूत्रसङ्ख्यायां पठितम्?"
            if stem in seen:
                continue
            seen.add(stem)
            others = [k for k, _ in items if k != num]
            if len(others) < 3:
                continue
            opts = [num] + rng.sample(others, 3)
            rng.shuffle(opts)
            questions.append({
                "id": det_id("corp-as", num),
                "track": ["net-73", "ap-sanskrit", "phd"],
                "domain": "vyakarana",
                "unit": "अष्टाध्यायी",
                "subtopic": num,
                "difficulty": 3,
                "type": "mcq",
                "stem": stem,
                "options": opts,
                "correct_index": opts.index(num),
                "explanation": f"«{text}» इति सूत्रम् अष्टाध्याय्याः {num} क्रमे अस्ति।",
                "citation": {"book_id": "ashtadhyayi", "work_title": "अष्टाध्यायी", "locus": num, "excerpt_sa": text, "author": "पाणिनिः"},
                "tags": ["corpus_generated", "ashtadhyayi"],
                "source_kind": "corpus_generated",
                "license": "original-shriradhakrishna-agplv3",
            })

    pack = {
        "pack_id": "generated-sanskrit-sahitya-qa",
        "title": "Shriradhakrishna Pratispardha — Corpus-Generated Classical Q&A",
        "version": "1.0.0",
        "license": "original-shriradhakrishna-agplv3",
        "questions": questions,
    }
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(pack, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"[OK] Generated {len(questions)} original citation-linked questions into {args.out}")


if __name__ == "__main__":
    main()
