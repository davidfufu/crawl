"""Batch process a range of chapters.

This script processes multiple chapters sequentially, useful for
running in parallel across multiple terminals.

Usage:
    python -m src.batch_process --start 1 --end 66
    python -m src.batch_process --start 67 --end 132 --finalize-only
    python -m src.batch_process --start 133 --end 198 --prepare-only

Features:
- Prepares chunks and/or finalizes chapters in the specified range
- Skips already-completed chapters
- Uses file locking for atomic status updates
- Handles errors gracefully (marks failed, continues)
"""

import argparse
import sys
import os
import time
from datetime import datetime

from .process_chapter import (
    TOTAL_CHAPTERS,
    load_status,
    prepare_chapter,
    finalize_chapter,
    get_chapter_chunks_path,
    get_chapter_processed_path,
    get_chapter_output_path,
    mark_completed,
    mark_failed,
)


def process_single(chapter_num: int, prepare_only: bool, finalize_only: bool) -> str:
    """
    Process a single chapter.
    Returns: 'completed', 'prepared', 'waiting', 'skipped', or 'failed'
    """
    status = load_status()

    # Skip if already completed
    if chapter_num in status["completed"]:
        return 'skipped'

    # Check if output already exists
    if get_chapter_output_path(chapter_num).exists():
        mark_completed(chapter_num)
        return 'completed'

    try:
        # Prepare chunks if needed
        if not finalize_only:
            chunks_path = get_chapter_chunks_path(chapter_num)
            if not chunks_path.exists():
                work_data = prepare_chapter(chapter_num)
                print(f"    Prepared {work_data['total_chunks']} chunks")

        if prepare_only:
            return 'prepared'

        # Check for processed file
        processed_path = get_chapter_processed_path(chapter_num)
        if not processed_path.exists():
            return 'waiting'

        # Finalize
        output_path = finalize_chapter(chapter_num)
        print(f"    Finalized -> {output_path.name}")
        return 'completed'

    except Exception as e:
        print(f"    Error: {e}")
        mark_failed(chapter_num, str(e))
        return 'failed'


def main():
    """Process a batch of chapters."""
    parser = argparse.ArgumentParser(
        description="Batch process a range of chapters"
    )
    parser.add_argument(
        "--start",
        type=int,
        required=True,
        help="Starting chapter number (inclusive)",
    )
    parser.add_argument(
        "--end",
        type=int,
        required=True,
        help="Ending chapter number (inclusive)",
    )
    parser.add_argument(
        "--prepare-only",
        action="store_true",
        help="Only prepare chunks, don't finalize",
    )
    parser.add_argument(
        "--finalize-only",
        action="store_true",
        help="Only finalize (copy processed JSON to output)",
    )

    args = parser.parse_args()

    # Validate range
    if args.start < 1:
        args.start = 1
    if args.end > TOTAL_CHAPTERS:
        args.end = TOTAL_CHAPTERS
    if args.start > args.end:
        print(f"Error: start ({args.start}) must be <= end ({args.end})", file=sys.stderr)
        sys.exit(1)

    mode = "prepare" if args.prepare_only else ("finalize" if args.finalize_only else "full")

    print("=" * 60)
    print(f"Batch Processing: Chapters {args.start} to {args.end}")
    print(f"Mode: {mode}")
    print(f"Started: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("=" * 60)

    # Get current status
    status = load_status()
    completed_in_range = [c for c in status["completed"] if args.start <= c <= args.end]
    print(f"Already completed in range: {len(completed_in_range)}")

    total = args.end - args.start + 1
    counts = {'completed': 0, 'prepared': 0, 'waiting': 0, 'skipped': 0, 'failed': 0}

    for chapter_num in range(args.start, args.end + 1):
        print(f"  [{chapter_num}]", end=" ")

        result = process_single(chapter_num, args.prepare_only, args.finalize_only)
        counts[result] += 1

        if result == 'skipped':
            print("skipped (done)")
        elif result == 'prepared':
            print("prepared")
        elif result == 'waiting':
            print("waiting (needs processing)")
        elif result == 'completed':
            print("completed")
        # failed already printed

    print("\n" + "=" * 60)
    print("Batch Processing Complete")
    print("=" * 60)
    print(f"Total in range:  {total}")
    print(f"Completed:       {counts['completed']}")
    print(f"Prepared:        {counts['prepared']}")
    print(f"Waiting:         {counts['waiting']}")
    print(f"Skipped:         {counts['skipped']}")
    print(f"Failed:          {counts['failed']}")
    print(f"Ended: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")

    if counts['waiting'] > 0:
        print(f"\n{counts['waiting']} chapters need manual processing.")
        print("Run 'python -m src.check_status --list pending' to see which ones.")


if __name__ == "__main__":
    main()
