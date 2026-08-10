"""Build HTML output from processed Arabic text.

This script takes a JSON file with processed segments and generates
a styled HTML reader page.

Usage:
    python -m src.build work/processed.json
    python -m src.build work/processed.json -o output/mytext.html
    python -m src.build work/chapter_1_processed.json --chapter-num 1 --total-chapters 198
"""

import argparse
import json
import sys
from pathlib import Path

from .processor import load_processed_segments
from .generator import HTMLGenerator


def main():
    """Build HTML from processed segments."""
    parser = argparse.ArgumentParser(
        description="Build HTML output from processed Arabic text"
    )
    parser.add_argument(
        "input_file",
        type=str,
        help="Path to the processed JSON file",
    )
    parser.add_argument(
        "-o", "--output",
        type=str,
        default=None,
        help="Output HTML file path (default: output/<input_name>.html)",
    )
    parser.add_argument(
        "-t", "--title",
        type=str,
        default=None,
        help="Title for the HTML page",
    )
    parser.add_argument(
        "--chapter-num",
        type=int,
        default=None,
        help="Current chapter number (enables navigation)",
    )
    parser.add_argument(
        "--total-chapters",
        type=int,
        default=None,
        help="Total number of chapters",
    )
    parser.add_argument(
        "--prev-chapter",
        type=int,
        default=None,
        help="Previous chapter number (auto-calculated if not provided)",
    )
    parser.add_argument(
        "--next-chapter",
        type=int,
        default=None,
        help="Next chapter number (auto-calculated if not provided)",
    )
    parser.add_argument(
        "--chapter-list",
        type=str,
        default=None,
        help="Path to JSON file with chapter list [{num, title}, ...]",
    )

    args = parser.parse_args()

    input_path = Path(args.input_file)
    if not input_path.exists():
        print(f"Error: Input file not found: {input_path}", file=sys.stderr)
        sys.exit(1)

    # Set default output path
    if args.output:
        output_path = Path(args.output)
    else:
        output_dir = Path(__file__).parent.parent / "output"
        output_dir.mkdir(exist_ok=True)
        output_path = output_dir / f"{input_path.stem.replace('_processed', '')}.html"

    # Load processed data
    print(f"Loading: {input_path}")

    data = json.loads(input_path.read_text(encoding="utf-8"))

    # Determine title
    if args.title:
        title = args.title
    elif "title" in data:
        title = data["title"]
    else:
        title = input_path.stem.replace("_processed", "").replace("_", " ").title()

    # Get segments directly from data (word-level format)
    segments = data.get("segments", [])
    print(f"Loaded {len(segments)} segments")

    # Count total words
    total_words = sum(len(seg.get("words", [])) for seg in segments)
    print(f"Total words: {total_words}")

    # Handle chapter navigation
    chapter_num = args.chapter_num
    total_chapters = args.total_chapters

    # Auto-calculate prev/next if chapter_num provided
    prev_chapter = args.prev_chapter
    next_chapter = args.next_chapter

    if chapter_num is not None and total_chapters is not None:
        if prev_chapter is None and chapter_num > 1:
            prev_chapter = chapter_num - 1
        if next_chapter is None and chapter_num < total_chapters:
            next_chapter = chapter_num + 1
        print(f"Chapter: {chapter_num} of {total_chapters}")

    # Load chapter list if provided
    chapter_list = None
    if args.chapter_list:
        chapter_list_path = Path(args.chapter_list)
        if chapter_list_path.exists():
            chapter_list = json.loads(chapter_list_path.read_text(encoding="utf-8"))
            print(f"Loaded chapter list with {len(chapter_list)} chapters")

    # Generate HTML
    generator = HTMLGenerator()
    html_content = generator.generate_reader_from_dicts(
        segments=segments,
        title=title,
        chapter_num=chapter_num,
        total_chapters=total_chapters,
        prev_chapter=prev_chapter,
        next_chapter=next_chapter,
        chapter_list=chapter_list
    )

    # Save output
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(html_content, encoding="utf-8")

    print(f"HTML saved to: {output_path}")
    print(f"\nOpen in browser: file://{output_path.absolute()}")


if __name__ == "__main__":
    main()
