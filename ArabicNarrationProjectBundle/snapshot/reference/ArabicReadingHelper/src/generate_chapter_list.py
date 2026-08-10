"""Generate chapter list JSON from input files.

This script reads all chapter files and extracts titles from the first line.

Usage:
    python -m src.generate_chapter_list
"""

import json
import re
from pathlib import Path

PROJECT_ROOT = Path(__file__).parent.parent
INPUT_DIR = PROJECT_ROOT / "input"
WORK_DIR = PROJECT_ROOT / "work"
CHAPTER_LIST_FILE = WORK_DIR / "chapter_list.json"


def extract_title(filepath: Path) -> str:
    """Extract chapter title from the first line of a file."""
    try:
        content = filepath.read_text(encoding="utf-8-sig")
        lines = content.strip().split('\n')
        if lines:
            # Get first non-empty line
            for line in lines:
                line = line.strip()
                if line:
                    # Clean up the title (remove chapter number prefix if present)
                    return line[:100]  # Limit to 100 chars
        return ""
    except Exception:
        return ""


def main():
    """Generate chapter list from input files."""
    # Find all chapter files
    chapter_files = list(INPUT_DIR.glob("*_chapter_*.txt"))

    if not chapter_files:
        print("No chapter files found in input/")
        return

    # Extract chapter numbers and sort
    chapters = []
    pattern = re.compile(r'_chapter_(\d+)\.txt$')

    for filepath in chapter_files:
        match = pattern.search(filepath.name)
        if match:
            chapter_num = int(match.group(1))
            title = extract_title(filepath)
            chapters.append({
                "num": chapter_num,
                "title": title,
                "file": filepath.name
            })

    # Sort by chapter number
    chapters.sort(key=lambda x: x["num"])

    print(f"Found {len(chapters)} chapters")

    # Save chapter list
    WORK_DIR.mkdir(exist_ok=True)
    CHAPTER_LIST_FILE.write_text(
        json.dumps(chapters, ensure_ascii=False, indent=2),
        encoding="utf-8"
    )

    print(f"Chapter list saved to: {CHAPTER_LIST_FILE}")

    # Show first few
    print("\nFirst 5 chapters:")
    for ch in chapters[:5]:
        title_preview = ch["title"][:40] + "..." if len(ch["title"]) > 40 else ch["title"]
        print(f"  {ch['num']}: {title_preview}")


if __name__ == "__main__":
    main()
