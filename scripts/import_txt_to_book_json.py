#!/usr/bin/env python3
# Shriradhakrishnasharnam Informatics — Shriradhakrishna Software Ecosystem
# Copyright (C) 2026 Shriradhakrishnasharnam Informatics
# Founder: B. R. Shriradhakrishnasharnam
# SPDX-License-Identifier: AGPL-3.0-or-later

"""Convert a classical Sanskrit .txt file (e.g. Valmik ramayan.txt) into
a normalized JSON book compatible with Shriradhakrishna Pratispardha."""

import argparse
import json
import pathlib
import re
import unicodedata

HEADING_RX = re.compile(
    r"^\s*(?:॥\s*)?((?:बाल|अयोध्या|अरण्य|किष्किन्धा|सुन्दर|युद्ध|उत्तर)?काण्डः?|सर्गः|अध्यायः|पर्व|उल्लासः|प्रकरणम्|अङ्कः|परिच्छेदः|पादः)\s*[\d०-९\-\.।॥\s]*.*$"
)


def parse_txt(text: str, book_id: str, title: str, author: str, domain: str):
    text = unicodedata.normalize("NFC", text).replace("\r\n", "\n")
    sections = []
    cur_name = "प्रारम्भः"
    cur_entries = []
    buf = []
    verse_no = 1

    def flush_buf():
        nonlocal verse_no
        joined = " ".join(x.strip() for x in buf if x.strip()).strip()
        buf.clear()
        if not joined:
            return
        num_match = re.search(r"॥\s*([\d०-९\.]+)\s*॥\s*$", joined)
        locus = num_match.group(1) if num_match else str(verse_no)
        cur_entries.append({"n": locus, "v": joined})
        verse_no += 1

    for raw_line in text.splitlines():
        line = raw_line.strip()
        if not line:
            flush_buf()
            continue
        if len(line) < 90 and HEADING_RX.match(line):
            flush_buf()
            if cur_entries:
                sections.append({"name": cur_name, "entries": cur_entries})
                cur_entries = []
            cur_name = re.sub(r"[।॥]+", "", line).strip()
            verse_no = 1
            continue
        buf.append(line)
        if "॥" in line:
            flush_buf()

    flush_buf()
    if cur_entries:
        sections.append({"name": cur_name, "entries": cur_entries})

    return {
        "license": "public-domain",
        "id": book_id,
        "title": title,
        "author": author,
        "domain": domain,
        "sections": sections,
    }


def main():
    ap = argparse.ArgumentParser(description="Convert classical Sanskrit .txt to normalized book JSON")
    ap.add_argument("input", type=pathlib.Path)
    ap.add_argument("-o", "--output", type=pathlib.Path, required=True)
    ap.add_argument("--id", required=True)
    ap.add_argument("--title", required=True)
    ap.add_argument("--author", default="अज्ञात / प्राचीन आचार्य")
    ap.add_argument("--domain", default="itihasa-purana")
    args = ap.parse_args()

    text = args.input.read_text(encoding="utf-8")
    book = parse_txt(text, args.id, args.title, args.author, args.domain)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(book, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    total = sum(len(s["entries"]) for s in book["sections"])
    print(f"[OK] Wrote {args.output} ({len(book['sections'])} sections, {total} entries)")


if __name__ == "__main__":
    main()
