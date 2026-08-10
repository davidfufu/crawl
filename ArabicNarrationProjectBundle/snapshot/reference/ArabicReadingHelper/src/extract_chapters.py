"""Extract individual chapters from a large Arabic text file.

Usage:
    python -m src.extract_chapters input.txt
    python -m src.extract_chapters input.txt --chapter 1
    python -m src.extract_chapters input.txt --chapter 1-5
    python -m src.extract_chapters input.txt --list
"""

import argparse
import re
import sys
from pathlib import Path


def find_chapters(content: str) -> list[tuple[int, int, str]]:
    """Find all chapter positions and titles in the content.

    Returns list of (line_number, chapter_number, title) tuples.
    """
    chapters = []
    lines = content.split('\n')

    # Pattern to match chapter headers like "ﺍﻟﻔﺻﻝ ‪ – 1‬" or "ﺍﻟﻔﺻﻝ ‪- 3‬" or "ﺍﻟﻔﺻﻝ ‪ :41‬"
    chapter_pattern = re.compile(r'ﺍﻟﻔﺻﻝ\s*‪?\s*[–\-:]\s*(\d+)')

    for i, line in enumerate(lines):
        match = chapter_pattern.search(line)
        if match:
            chapter_num = int(match.group(1))
            # Extract chapter title (the rest after the number)
            title = line.strip()
            chapters.append((i, chapter_num, title))

    return chapters


def extract_chapter(content: str, chapters: list[tuple[int, int, str]], chapter_num: int) -> str:
    """Extract a single chapter's content."""
    lines = content.split('\n')

    # Find start and end line for this chapter
    start_line = None
    end_line = None

    for i, (line_num, num, title) in enumerate(chapters):
        if num == chapter_num:
            start_line = line_num
            # End is either the next chapter or end of file
            if i + 1 < len(chapters):
                end_line = chapters[i + 1][0]
            else:
                end_line = len(lines)
            break

    if start_line is None:
        return None

    return '\n'.join(lines[start_line:end_line]).strip()


def main():
    parser = argparse.ArgumentParser(
        description="Extract individual chapters from a large Arabic text file"
    )
    parser.add_argument(
        "input_file",
        type=str,
        help="Path to the input text file",
    )
    parser.add_argument(
        "--chapter", "-c",
        type=str,
        default=None,
        help="Chapter number or range (e.g., '1' or '1-5')",
    )
    parser.add_argument(
        "--list", "-l",
        action="store_true",
        help="List all chapters without extracting",
    )
    parser.add_argument(
        "--output-dir", "-o",
        type=str,
        default="input",
        help="Output directory for extracted chapters (default: input)",
    )

    args = parser.parse_args()

    input_path = Path(args.input_file)
    if not input_path.exists():
        print(f"Error: Input file not found: {input_path}", file=sys.stderr)
        sys.exit(1)

    # Read the file
    content = input_path.read_text(encoding='utf-8')

    # Find all chapters
    chapters = find_chapters(content)

    if not chapters:
        print("No chapters found in the file.", file=sys.stderr)
        sys.exit(1)

    print(f"Found {len(chapters)} chapters")

    # List mode
    if args.list:
        print("\nChapters:")
        for line_num, num, title in chapters:
            # Truncate title for display
            display_title = title[:80] + "..." if len(title) > 80 else title
            print(f"  Chapter {num}: {display_title}")
        return

    # Determine which chapters to extract
    if args.chapter is None:
        print("Use --chapter to specify which chapter(s) to extract, or --list to see all chapters")
        return

    # Parse chapter argument
    if '-' in args.chapter:
        start, end = args.chapter.split('-')
        chapter_nums = list(range(int(start), int(end) + 1))
    else:
        chapter_nums = [int(args.chapter)]

    # Create output directory
    output_dir = Path(args.output_dir)
    output_dir.mkdir(exist_ok=True)

    # Extract chapters
    base_name = input_path.stem

    for chapter_num in chapter_nums:
        chapter_content = extract_chapter(content, chapters, chapter_num)

        if chapter_content is None:
            print(f"Chapter {chapter_num} not found", file=sys.stderr)
            continue

        output_file = output_dir / f"{base_name}_chapter_{chapter_num}.txt"
        output_file.write_text(chapter_content, encoding='utf-8')

        # Count lines for info
        line_count = len(chapter_content.split('\n'))
        print(f"Extracted Chapter {chapter_num}: {output_file} ({line_count} lines)")


if __name__ == "__main__":
    main()
