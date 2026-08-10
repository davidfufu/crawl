"""Add Arabic diacritics (tashkeel) to processed chapter JSON files.

Walks output/data/chapter_*.json and vocalizes every word's `arabic`
field in place using mishkal. Original (bare) Arabic moved to
`arabic_bare` so it can be restored or used as a fallback.

Usage:
    python -m src.vocalize                # vocalize all chapters
    python -m src.vocalize --chapter 1    # vocalize one chapter
    python -m src.vocalize --restore      # revert: copy arabic_bare back to arabic
"""

import argparse
import json
import sys
from pathlib import Path

from mishkal.tashkeel import TashkeelClass


ROOT = Path(__file__).resolve().parent.parent
BOOKS_DIR = ROOT / "output" / "books"


def vocalize_word(vocalizer: TashkeelClass, text: str) -> str:
    if not text or not text.strip():
        return text
    result = vocalizer.tashkeel(text).strip()
    return result or text


def vocalize_chapter(path: Path, vocalizer: TashkeelClass) -> int:
    data = json.loads(path.read_text(encoding="utf-8"))
    count = 0
    for segment in data.get("segments", []):
        for word in segment.get("words", []):
            bare = word.get("arabic", "")
            if not bare:
                continue
            if "arabic_bare" not in word:
                word["arabic_bare"] = bare
            word["arabic"] = vocalize_word(vocalizer, word["arabic_bare"])
            count += 1
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
    return count


def restore_chapter(path: Path) -> int:
    data = json.loads(path.read_text(encoding="utf-8"))
    count = 0
    for segment in data.get("segments", []):
        for word in segment.get("words", []):
            if "arabic_bare" in word:
                word["arabic"] = word["arabic_bare"]
                count += 1
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
    return count


def main():
    parser = argparse.ArgumentParser(description="Vocalize chapter JSON files.")
    parser.add_argument("--book", type=str, help="Book slug (folder name under output/books/). Defaults to all books.")
    parser.add_argument("--chapter", type=int, help="Specific chapter number")
    parser.add_argument("--restore", action="store_true", help="Restore bare Arabic")
    args = parser.parse_args()

    if not BOOKS_DIR.exists():
        print(f"Books directory not found: {BOOKS_DIR}", file=sys.stderr)
        sys.exit(1)

    if args.book:
        book_dirs = [BOOKS_DIR / args.book]
    else:
        book_dirs = [p for p in sorted(BOOKS_DIR.iterdir()) if p.is_dir()]

    paths = []
    for bd in book_dirs:
        data_dir = bd / "data"
        if not data_dir.exists():
            continue
        if args.chapter is not None:
            paths.append(data_dir / f"chapter_{args.chapter}.json")
        else:
            paths.extend(sorted(data_dir.glob("chapter_*.json")))

    if args.restore:
        total = 0
        for p in paths:
            if not p.exists():
                print(f"Skip (missing): {p.name}")
                continue
            n = restore_chapter(p)
            print(f"{p.parent.parent.name}/{p.name}: restored {n} words")
            total += n
        print(f"\nTotal restored: {total}")
        return

    vocalizer = TashkeelClass()
    total = 0
    for p in paths:
        if not p.exists():
            print(f"Skip (missing): {p.name}")
            continue
        n = vocalize_chapter(p, vocalizer)
        print(f"{p.parent.parent.name}/{p.name}: vocalized {n} words")
        total += n
    print(f"\nTotal vocalized: {total}")


if __name__ == "__main__":
    main()
