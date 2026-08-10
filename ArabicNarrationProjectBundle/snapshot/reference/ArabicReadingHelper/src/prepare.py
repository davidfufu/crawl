"""Prepare Arabic text for processing with Claude Code.

This script reads an Arabic text file, segments it into chunks,
and saves them to a work file for Claude Code to process.

Usage:
    python -m src.prepare input/mytext.txt

This creates work/chunks.json with the text ready for processing.
"""

import argparse
import json
import sys
from pathlib import Path

from .parser import ArabicTextParser
from .processor import PROCESSING_PROMPT


def main():
    """Prepare Arabic text for Claude Code processing."""
    parser = argparse.ArgumentParser(
        description="Prepare Arabic text for processing with Claude Code"
    )
    parser.add_argument(
        "input_file",
        type=str,
        help="Path to the Arabic text file (.txt)",
    )
    parser.add_argument(
        "-o", "--output",
        type=str,
        default=None,
        help="Output JSON file path (default: work/<input_name>_chunks.json)",
    )
    parser.add_argument(
        "--chunk-size",
        type=int,
        default=500,
        help="Maximum characters per chunk (default: 500)",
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
        work_dir = Path(__file__).parent.parent / "work"
        work_dir.mkdir(exist_ok=True)
        output_path = work_dir / f"{input_path.stem}_chunks.json"

    # Parse and segment the text
    text_parser = ArabicTextParser()

    print(f"Loading: {input_path}")
    text = text_parser.load_file(str(input_path))

    print(f"Segmenting text (max {args.chunk_size} chars per chunk)...")
    chunks = text_parser.create_chunks(text, max_chars=args.chunk_size)

    print(f"Created {len(chunks)} chunks")

    # Save chunks to work file
    work_data = {
        "source_file": str(input_path),
        "title": input_path.stem,
        "total_chunks": len(chunks),
        "chunks": [
            {
                "index": i,
                "text": chunk,
                "processed": False,
            }
            for i, chunk in enumerate(chunks)
        ],
    }

    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(
        json.dumps(work_data, ensure_ascii=False, indent=2),
        encoding="utf-8"
    )

    print(f"\nChunks saved to: {output_path}")
    print("\n" + "=" * 60)
    print("NEXT STEPS:")
    print("=" * 60)
    print(f"""
1. Ask Claude Code to process the chunks:

   "Read {output_path} and process each Arabic text chunk.
   For each chunk, provide the four layers (Arabic, pronunciation,
   romanization, translation) and save to work/{input_path.stem}_processed.json"

2. Or process chunks one at a time by asking:

   "Process this Arabic text and return JSON with segments:"

   Then paste the chunk text.

3. After processing, generate HTML:

   python -m src.build work/{input_path.stem}_processed.json
""")

    # Also print the prompt template for reference
    print("=" * 60)
    print("PROMPT TEMPLATE FOR PROCESSING:")
    print("=" * 60)
    print(PROCESSING_PROMPT)
    print("\n[Paste Arabic text after the prompt above]")


if __name__ == "__main__":
    main()
