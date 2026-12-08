"""Build App/Resources/bible.json from the public-domain 1893 Urmia Bible and the World English Bible.

Usage:
    git clone --depth 1 https://github.com/abrahameishow/assyrian-bible-api sources/urmia
    git clone --depth 1 https://github.com/TehShrike/world-english-bible sources/web
    python3 -I tools/import_urmia.py --urmia sources/urmia --web sources/web/json \
        --out App/Resources/bible.json

Sources
  * Aramaic: Urmia Bible (American mission, Urmia 1852; London edition 1893), Assyrian
    Neo-Aramaic, public domain. Digital text by the assyrian-bible-api project (MIT licence),
    transcribed from the Archive.org scans. Books are still being typed up: re-run this
    script to pick up new ones.
  * English: World English Bible, public domain.

Verses are paired by English verse number. Every verse of every book is kept in English;
the Aramaic and its pronunciation guide are added wherever the Urmia text has that verse.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from build_bible import CANON, OT  # noqa: E402
from transliterate import transliterate  # noqa: E402

# File/book names used by both sources, in canonical order (matches CANON).
NAMES = ("genesis exodus leviticus numbers deuteronomy joshua judges ruth 1samuel 2samuel 1kings "
         "2kings 1chronicles 2chronicles ezra nehemiah esther job psalms proverbs ecclesiastes "
         "songofsongs isaiah jeremiah lamentations ezekiel daniel hosea joel amos obadiah jonah micah "
         "nahum habakkuk zephaniah haggai zechariah malachi matthew mark luke john acts romans "
         "1corinthians 2corinthians galatians ephesians philippians colossians 1thessalonians "
         "2thessalonians 1timothy 2timothy titus philemon hebrews james 1peter 2peter 1john 2john "
         "3john jude revelation").split()
WEB_FILE = {"songofsongs": "songofsolomon"}
ENGLISH_TITLE = {"songofsongs": "Song of Songs", "1samuel": "1 Samuel", "2samuel": "2 Samuel",
                 "1kings": "1 Kings", "2kings": "2 Kings", "1chronicles": "1 Chronicles",
                 "2chronicles": "2 Chronicles", "1corinthians": "1 Corinthians",
                 "2corinthians": "2 Corinthians", "1thessalonians": "1 Thessalonians",
                 "2thessalonians": "2 Thessalonians", "1timothy": "1 Timothy", "2timothy": "2 Timothy",
                 "1peter": "1 Peter", "2peter": "2 Peter", "1john": "1 John", "2john": "2 John",
                 "3john": "3 John"}
assert len(NAMES) == len(CANON) == 66


def load_web(path: str) -> dict[tuple[int, int], str]:
    verses: dict[tuple[int, int], list[str]] = {}
    with open(path, encoding="utf-8") as f:
        for item in json.load(f):
            if item.get("type") in ("paragraph text", "line text") and "verseNumber" in item:
                verses.setdefault((item["chapterNumber"], item["verseNumber"]), []).append(item["value"])
    return {k: re.sub(r"\s+", " ", " ".join(v)).strip() for k, v in verses.items()}


def load_urmia(root: str) -> dict[str, tuple[str, dict[tuple[int, int], str]]]:
    out = {}
    for testament in ("oldtestament", "newtestament"):
        with open(os.path.join(root, "books", testament + ".json"), encoding="utf-8") as f:
            data = json.load(f)
        for book in data.get("books", []):
            verses = {}
            for ch in book.get("chapters", []):
                for v in ch.get("verses", []) or []:
                    text = (v.get("verseText") or "").strip()
                    if text:
                        verses[(int(ch["en"]), int(v["verseNumberEn"]))] = re.sub(r"\s*\n\s*", " ", text)
            name = (book.get("bookNameAs") or "").strip().rstrip(".").strip()
            out[book["bookNameEn"].lower()] = (name, verses)
    return out


def _roman(name: str | None) -> str | None:
    """Pronunciation of a book title, only when the title is vowel-pointed."""
    if not name:
        return None
    text, unpointed = transliterate(name, "simple")
    return None if unpointed else text


def build(urmia_root: str, web_dir: str):
    urmia = load_urmia(urmia_root)
    books, report = [], []
    for order, (bid, name) in enumerate(zip(CANON, NAMES), 1):
        english = load_web(os.path.join(web_dir, WEB_FILE.get(name, name) + ".json"))
        syr_name, aramaic = urmia.get(name, (None, {}))
        for ref in sorted(set(aramaic) - set(english)):
            report.append(f"{bid} {ref[0]}:{ref[1]} only in Aramaic")
        chapters: dict[int, list] = {}
        for (ch, vs) in sorted(english):
            verse = {"number": vs, "english": english[(ch, vs)]}
            a = aramaic.get((ch, vs))
            if a:
                simple, unpointed = transliterate(a, "simple")
                verse.update(aramaic=a, pronunciationSimple=simple,
                             pronunciation=transliterate(a, "scholarly")[0])
                if unpointed:
                    verse["unpointedWords"] = len(unpointed)
            chapters.setdefault(ch, []).append(verse)
        books.append({
            "id": bid, "order": order, "testament": "OT" if bid in OT else "NT",
            "nameEnglish": ENGLISH_TITLE.get(name, name.capitalize()),
            "nameSyriac": syr_name or None,
            "nameRoman": _roman(syr_name),
            "hasAramaic": bool(aramaic),
            "chapters": [{"number": c, "verses": vs} for c, vs in sorted(chapters.items())],
        })
    return {"books": books}, report


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--urmia", required=True, help="clone of abrahameishow/assyrian-bible-api")
    ap.add_argument("--web", required=True, help="json folder of TehShrike/world-english-bible")
    ap.add_argument("--out", default="App/Resources/bible.json")
    args = ap.parse_args()
    data, report = build(args.urmia, args.web)
    with open(args.out, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, separators=(",", ":"))
    total = sum(len(c["verses"]) for b in data["books"] for c in b["chapters"])
    ara = sum(1 for b in data["books"] for c in b["chapters"] for v in c["verses"] if "aramaic" in v)
    print(f"Wrote {args.out}: {len(data['books'])} books, {total} verses, {ara} with Aramaic")
    for b in data["books"]:
        n = sum(1 for c in b["chapters"] for v in c["verses"] if "aramaic" in v)
        if n:
            t = sum(len(c["verses"]) for c in b["chapters"])
            print(f"  {b['nameEnglish']}: {n}/{t} verses in Aramaic")
    if report:
        print(f"{len(report)} verses only in Aramaic (first 20):", *report[:20], sep="\n  ")


if __name__ == "__main__":
    main()
