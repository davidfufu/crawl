"""Process a single chapter from text to JSON.

This script processes one chapter through the pipeline:
1. Read chapter text from input/
2. Split into chunks for Claude processing
3. After manual processing, copy JSON to output/data/
4. Update processing status

Usage:
    python -m src.process_chapter <chapter_num>
    python -m src.process_chapter 1 --prepare-only
    python -m src.process_chapter 1 --finalize
"""

import argparse
import json
import shutil
import sys
from pathlib import Path
from datetime import datetime
import fcntl
import os

from .parser import ArabicTextParser
from .processor import PROCESSING_PROMPT


# Paths
PROJECT_ROOT = Path(__file__).parent.parent
INPUT_DIR = PROJECT_ROOT / "input"
WORK_DIR = PROJECT_ROOT / "work"
OUTPUT_DATA_DIR = PROJECT_ROOT / "output" / "data"
STATUS_FILE = WORK_DIR / "processing_status.json"

# Total chapters
TOTAL_CHAPTERS = 198


def get_chapter_input_path(chapter_num: int) -> Path:
    """Get the input file path for a chapter."""
    return INPUT_DIR / f"Reverend Insanity 1 Arabic_chapter_{chapter_num}.txt"


def get_chapter_chunks_path(chapter_num: int) -> Path:
    """Get the chunks file path for a chapter."""
    return WORK_DIR / f"chapter_{chapter_num}_chunks.json"


def get_chapter_processed_path(chapter_num: int) -> Path:
    """Get the processed JSON file path for a chapter (in work dir)."""
    return WORK_DIR / f"chapter_{chapter_num}_processed.json"


def get_chapter_output_path(chapter_num: int) -> Path:
    """Get the output JSON file path for a chapter (in output/data)."""
    return OUTPUT_DATA_DIR / f"chapter_{chapter_num}.json"


def load_status() -> dict:
    """Load the processing status file with file locking."""
    WORK_DIR.mkdir(exist_ok=True)

    if not STATUS_FILE.exists():
        return {
            "total_chapters": TOTAL_CHAPTERS,
            "completed": [],
            "in_progress": {},
            "failed": [],
            "pending": list(range(1, TOTAL_CHAPTERS + 1))
        }

    with open(STATUS_FILE, 'r') as f:
        fcntl.flock(f.fileno(), fcntl.LOCK_SH)
        try:
            return json.load(f)
        finally:
            fcntl.flock(f.fileno(), fcntl.LOCK_UN)


def save_status(status: dict) -> None:
    """Save the processing status file with file locking."""
    WORK_DIR.mkdir(exist_ok=True)

    with open(STATUS_FILE, 'w') as f:
        fcntl.flock(f.fileno(), fcntl.LOCK_EX)
        try:
            json.dump(status, f, indent=2)
        finally:
            fcntl.flock(f.fileno(), fcntl.LOCK_UN)


def claim_chapter(chapter_num: int, worker_id: str) -> bool:
    """Attempt to claim a chapter for processing. Returns True if claimed."""
    status = load_status()

    # Check if already completed
    if chapter_num in status["completed"]:
        return False

    # Check if already in progress by another worker
    if str(chapter_num) in status["in_progress"]:
        return False

    # Check if in failed list - allow retry
    status["failed"] = [f for f in status["failed"] if f.get("chapter") != chapter_num]

    # Remove from pending if there
    if chapter_num in status["pending"]:
        status["pending"].remove(chapter_num)

    # Mark as in progress
    status["in_progress"][str(chapter_num)] = {
        "worker": worker_id,
        "started": datetime.now().isoformat()
    }

    save_status(status)
    return True


def mark_completed(chapter_num: int) -> None:
    """Mark a chapter as completed."""
    status = load_status()

    # Remove from in_progress
    status["in_progress"].pop(str(chapter_num), None)

    # Add to completed if not already there
    if chapter_num not in status["completed"]:
        status["completed"].append(chapter_num)
        status["completed"].sort()

    # Remove from pending
    if chapter_num in status["pending"]:
        status["pending"].remove(chapter_num)

    save_status(status)


def mark_failed(chapter_num: int, error: str) -> None:
    """Mark a chapter as failed."""
    status = load_status()

    # Remove from in_progress
    status["in_progress"].pop(str(chapter_num), None)

    # Add to failed
    status["failed"].append({
        "chapter": chapter_num,
        "error": error,
        "time": datetime.now().isoformat()
    })

    save_status(status)


def release_claim(chapter_num: int) -> None:
    """Release a claim without marking complete or failed."""
    status = load_status()
    status["in_progress"].pop(str(chapter_num), None)
    if chapter_num not in status["pending"] and chapter_num not in status["completed"]:
        status["pending"].append(chapter_num)
        status["pending"].sort()
    save_status(status)


def prepare_chapter(chapter_num: int) -> dict:
    """Prepare a chapter by splitting into chunks."""
    input_path = get_chapter_input_path(chapter_num)

    if not input_path.exists():
        raise FileNotFoundError(f"Chapter file not found: {input_path}")

    parser = ArabicTextParser()
    text = parser.load_file(str(input_path))
    chunks = parser.create_chunks(text, max_chars=500)

    # Extract chapter title from first line if available
    lines = text.split('\n')
    title = lines[0].strip() if lines else f"Chapter {chapter_num}"

    work_data = {
        "source_file": str(input_path),
        "chapter_num": chapter_num,
        "title": title,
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

    # Save chunks file
    chunks_path = get_chapter_chunks_path(chapter_num)
    chunks_path.parent.mkdir(parents=True, exist_ok=True)
    chunks_path.write_text(
        json.dumps(work_data, ensure_ascii=False, indent=2),
        encoding="utf-8"
    )

    return work_data


def finalize_chapter(chapter_num: int) -> Path:
    """Copy processed JSON to output/data and mark as completed."""
    processed_path = get_chapter_processed_path(chapter_num)

    if not processed_path.exists():
        raise FileNotFoundError(f"Processed file not found: {processed_path}")

    # Read and validate
    data = json.loads(processed_path.read_text(encoding="utf-8"))
    segments = data.get("segments", [])

    if not segments:
        raise ValueError("No segments found in processed file")

    # Ensure title is set
    if "title" not in data:
        data["title"] = f"Chapter {chapter_num}"

    # Ensure chapter_num is set
    data["chapter_num"] = chapter_num

    # Copy to output/data
    output_path = get_chapter_output_path(chapter_num)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(
        json.dumps(data, ensure_ascii=False, indent=2),
        encoding="utf-8"
    )

    # Mark completed
    mark_completed(chapter_num)

    return output_path


def main():
    """Process a single chapter."""
    parser = argparse.ArgumentParser(
        description="Process a single chapter from text to JSON"
    )
    parser.add_argument(
        "chapter_num",
        type=int,
        help="Chapter number to process (1-198)",
    )
    parser.add_argument(
        "--skip-if-done",
        action="store_true",
        help="Skip if chapter is already completed",
    )
    parser.add_argument(
        "--worker-id",
        type=str,
        default=f"worker-{os.getpid()}",
        help="Worker identifier for status tracking",
    )
    parser.add_argument(
        "--prepare-only",
        action="store_true",
        help="Only prepare chunks, don't finalize",
    )
    parser.add_argument(
        "--finalize",
        action="store_true",
        help="Finalize: copy processed JSON to output/data",
    )

    args = parser.parse_args()
    chapter_num = args.chapter_num

    if chapter_num < 1 or chapter_num > TOTAL_CHAPTERS:
        print(f"Error: Chapter number must be between 1 and {TOTAL_CHAPTERS}", file=sys.stderr)
        sys.exit(1)

    # Check if already done
    if args.skip_if_done:
        status = load_status()
        if chapter_num in status["completed"]:
            print(f"Chapter {chapter_num} already completed, skipping")
            sys.exit(0)

    # Finalize mode
    if args.finalize:
        print(f"Finalizing chapter {chapter_num}...")
        try:
            output_path = finalize_chapter(chapter_num)
            print(f"JSON saved to: {output_path}")
            print(f"Chapter {chapter_num} marked as completed")
        except Exception as e:
            print(f"Error: {e}", file=sys.stderr)
            sys.exit(1)
        sys.exit(0)

    # Normal processing
    try:
        # Step 1: Prepare chunks
        print(f"=== Processing Chapter {chapter_num} ===")
        print(f"Step 1: Preparing chunks...")

        chunks_path = get_chapter_chunks_path(chapter_num)
        if chunks_path.exists():
            print(f"  Chunks file already exists: {chunks_path}")
            work_data = json.loads(chunks_path.read_text(encoding="utf-8"))
        else:
            work_data = prepare_chapter(chapter_num)
            print(f"  Created {work_data['total_chunks']} chunks")
            print(f"  Saved to: {chunks_path}")

        if args.prepare_only:
            print("\n--prepare-only flag set, stopping here.")
            print(f"\nNext steps:")
            print(f"1. Process chunks with Claude")
            print(f"2. Save result to: {get_chapter_processed_path(chapter_num)}")
            print(f"3. Run: python -m src.process_chapter {chapter_num} --finalize")
            sys.exit(0)

        # Step 2: Check for processed file
        processed_path = get_chapter_processed_path(chapter_num)
        if not processed_path.exists():
            print(f"\nStep 2: Processed file not found: {processed_path}")
            print("\n" + "=" * 60)
            print("MANUAL PROCESSING REQUIRED")
            print("=" * 60)
            print(f"""
Chunks have been prepared at:
  {chunks_path}

Process each chunk with Claude using this prompt:
{PROCESSING_PROMPT}
[paste chunk text here]

Combine results and save to:
  {processed_path}

Format:
{{
  "title": "Chapter Title",
  "chapter_num": {chapter_num},
  "segments": [
    {{"words": [...]}},
    ...
  ]
}}

Then finalize:
  python -m src.process_chapter {chapter_num} --finalize
""")
            sys.exit(0)

        # Step 3: Finalize
        print(f"\nStep 2: Found processed file, finalizing...")
        output_path = finalize_chapter(chapter_num)
        print(f"  JSON saved to: {output_path}")
        print(f"\n=== Chapter {chapter_num} completed! ===")
        print(f"View at: output/index.html#/{chapter_num}")

    except Exception as e:
        print(f"\nError processing chapter {chapter_num}: {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
