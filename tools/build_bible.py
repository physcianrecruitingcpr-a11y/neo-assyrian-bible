"""Build App/Resources/bible.json from USFM files.

Usage:
    python3 -I tools/build_bible.py --aramaic path/to/aii_usfm --english path/to/engwebp_usfm \
        --out App/Resources/bible.json

Inputs are folders of .usfm/.SFM files, as downloaded from eBible.org:
  * Aramaic:  https://ebible.org/details.php?id=aii   (CC BY-NC-ND 4.0, NT + Psalms)
  * English:  https://ebible.org/details.php?id=engwebp (World English Bible, public domain)

Verses are paired by reference (book, chapter, verse). Mismatches are printed as a
report so they can be checked by hand. The Aramaic text is copied unchanged, as its
licence requires; the pronunciation guide is stored in separate fields.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import sys
from collections import defaultdict

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from transliterate import transliterate  # noqa: E402

OT = ("GEN EXO LEV NUM DEU JOS JDG RUT 1SA 2SA 1KI 2KI 1CH 2CH EZR NEH EST JOB PSA PRO ECC SNG "
      "ISA JER LAM EZK DAN HOS JOL AMO OBA JON MIC NAM HAB ZEP HAG ZEC MAL").split()
NT = ("MAT MRK LUK JHN ACT ROM 1CO 2CO GAL EPH PHP COL 1TH 2TH 1TI 2TI TIT PHM HEB JAS 1PE 2PE "
      "1JN 2JN 3JN JUD REV").split()
CANON = OT + NT

# Notes, cross references and other non-verse content to drop entirely.
_DROP = re.compile(r"\\(f|fe|x|ef|ex)\s.*?\\\1\*", re.S)
# Word-level markup: \w word|lemma="..."\w*  ->  word
_WORD = re.compile(r"\\\+?w\s+([^|\\]*?)(\|[^\\]*)?\\\+?w\*")
_MARK = re.compile(r"\\\+?[a-z0-9]+\*?\s?")


def clean(text: str) -> str:
    text = _DROP.sub("", text)
    text = _WORD.sub(r"\1", text)
    text = _MARK.sub("", text)
    return re.sub(r"\s+", " ", text).strip()


def parse_usfm(path: str):
    """Yield (book_id, header_name, {(chapter, verse): text})."""
    book, name, chapter, verse = None, None, 0, None
    verses: dict[tuple[int, int], str] = defaultdict(str)
    with open(path, encoding="utf-8-sig") as f:
        for raw in f:
            line = raw.rstrip("\n")
            m = re.match(r"\\id\s+(\w{3})", line)
            if m:
                book = m.group(1).upper()
                continue
            m = re.match(r"\\(h|toc2)\s+(.*)", line)
            if m and not name:
                name = m.group(2).strip()
                continue
            m = re.match(r"\\c\s+(\d+)", line)
            if m:
                chapter, verse = int(m.group(1)), None
                continue
            # A line may hold several \v markers.
            parts = re.split(r"\\v\s+(\d+)(?:-\d+)?\s*", line)
            if len(parts) > 1:
                if verse is not None and parts[0].strip():
                    verses[(chapter, verse)] += " " + parts[0]
                for i in range(1, len(parts), 2):
                    verse = int(parts[i])
                    verses[(chapter, verse)] += " " + parts[i + 1]
            elif verse is not None and not re.match(r"\\(s\d?|ms\d?|mr|d|r|sp|cl)\b", line):
                verses[(chapter, verse)] += " " + line
    if book:
        yield book, name, {k: clean(v) for k, v in verses.items() if clean(v)}


def load(folder: str):
    books = {}
    for fn in sorted(os.listdir(folder)):
        if fn.lower().endswith((".usfm", ".sfm")):
            for book, name, verses in parse_usfm(os.path.join(folder, fn)):
                if book in CANON:
                    books[book] = (name, verses)
    return books


def build(aramaic_dir: str, english_dir: str) -> dict:
    ara, eng = load(aramaic_dir), load(english_dir)
    report = []
    out_books = []
    for order, bid in enumerate(CANON, 1):
        if bid not in eng and bid not in ara:
            continue
        en_name, en_verses = eng.get(bid, (bid, {}))
        syr_name, ar_verses = ara.get(bid, (None, {}))
        refs = sorted(set(en_verses) | set(ar_verses))
        chapters = defaultdict(list)
        for ch, vs in refs:
            a = ar_verses.get((ch, vs))
            e = en_verses.get((ch, vs))
            if ar_verses and (a is None or e is None):
                report.append(f"{bid} {ch}:{vs} missing in {'Aramaic' if a is None else 'English'}")
            verse = {"number": vs, "english": e or ""}
            if a:
                simple, unpointed = transliterate(a, "simple")
                verse.update(aramaic=a, pronunciationSimple=simple,
                             pronunciation=transliterate(a, "scholarly")[0])
                if unpointed:
                    verse["unpointedWords"] = len(unpointed)
            chapters[ch].append(verse)
        out_books.append({
            "id": bid,
            "order": order,
            "testament": "OT" if bid in OT else "NT",
            "nameEnglish": en_name or bid,
            "nameSyriac": syr_name,
            "nameRoman": transliterate(syr_name, "simple")[0] if syr_name else None,
            "hasAramaic": bool(ar_verses),
            "chapters": [{"number": c, "verses": chapters[c]} for c in sorted(chapters)],
        })
    return {"books": out_books}, report


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--aramaic", required=True)
    ap.add_argument("--english", required=True)
    ap.add_argument("--out", default="App/Resources/bible.json")
    args = ap.parse_args()
    data, report = build(args.aramaic, args.english)
    with open(args.out, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, separators=(",", ":"))
    n = sum(len(c["verses"]) for b in data["books"] for c in b["chapters"])
    print(f"Wrote {args.out}: {len(data['books'])} books, {n} verses")
    if report:
        print(f"{len(report)} alignment issues (first 50):")
        print("\n".join(report[:50]))


if __name__ == "__main__":
    main()
