"""Monitor processing progress.

This script displays the current status of chapter processing.

Usage:
    python -m src.check_status
    python -m src.check_status --watch        # Auto-refresh every 5 seconds
    python -m src.check_status --watch --interval 2
    python -m src.check_status --list pending # List pending chapters
    python -m src.check_status --list failed  # List failed chapters
    python -m src.check_status --next         # Get next available chapter
    python -m src.check_status --claim N      # Claim chapter N for processing
"""

import argparse
import sys
import time
import os
from datetime import datetime

from .process_chapter import (
    TOTAL_CHAPTERS,
    load_status,
    save_status,
    get_chapter_processed_path,
    get_chapter_chunks_path,
    get_chapter_output_path,
    STATUS_FILE,
)


def clear_screen():
    """Clear the terminal screen."""
    os.system('cls' if os.name == 'nt' else 'clear')


def progress_bar(current: int, total: int, width: int = 40) -> str:
    """Create a text progress bar."""
    pct = current / total if total > 0 else 0
    filled = int(width * pct)
    bar = '█' * filled + '░' * (width - filled)
    return f"[{bar}] {current}/{total} ({pct*100:.1f}%)"


def display_status(verbose: bool = False):
    """Display the current processing status."""
    status = load_status()

    completed = status.get("completed", [])
    in_progress = status.get("in_progress", {})
    failed = status.get("failed", [])
    pending = status.get("pending", [])
    total = status.get("total_chapters", TOTAL_CHAPTERS)

    # Calculate stats
    num_completed = len(completed)
    num_in_progress = len(in_progress)
    num_failed = len(failed)
    num_pending = len(pending)

    # Chapters that have processed files but aren't marked completed
    ready_to_build = []
    for ch in pending:
        if get_chapter_processed_path(ch).exists():
            ready_to_build.append(ch)

    print("=" * 60)
    print("Chapter Processing Status")
    print(f"Status file: {STATUS_FILE}")
    print(f"Last updated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("=" * 60)

    # Progress bar
    print(f"\nProgress: {progress_bar(num_completed, total)}")

    # Summary
    print(f"\n{'Category':<20} {'Count':>8}")
    print("-" * 30)
    print(f"{'Completed':<20} {num_completed:>8}")
    print(f"{'In Progress':<20} {num_in_progress:>8}")
    print(f"{'Ready to Build':<20} {len(ready_to_build):>8}")
    print(f"{'Pending':<20} {num_pending:>8}")
    print(f"{'Failed':<20} {num_failed:>8}")
    print("-" * 30)
    print(f"{'Total':<20} {total:>8}")

    # In-progress details
    if in_progress:
        print(f"\n--- In Progress ({num_in_progress}) ---")
        for ch_str, info in sorted(in_progress.items(), key=lambda x: int(x[0])):
            worker = info.get("worker", "unknown") if isinstance(info, dict) else info
            started = info.get("started", "?") if isinstance(info, dict) else "?"
            print(f"  Chapter {ch_str}: {worker} (started {started})")

    # Ready to build
    if ready_to_build:
        print(f"\n--- Ready to Build ({len(ready_to_build)}) ---")
        print(f"  Chapters: {ready_to_build[:20]}{'...' if len(ready_to_build) > 20 else ''}")
        print("  Run: python -m src.batch_process --start X --end Y --build-only")

    # Failed details
    if failed:
        print(f"\n--- Failed ({num_failed}) ---")
        for f in failed[-10:]:  # Show last 10
            ch = f.get("chapter", "?")
            err = f.get("error", "Unknown error")[:50]
            t = f.get("time", "?")
            print(f"  Chapter {ch}: {err}")
        if len(failed) > 10:
            print(f"  ... and {len(failed) - 10} more")

    if verbose:
        # Pending list
        if pending:
            print(f"\n--- Pending ({num_pending}) ---")
            # Group into ranges
            ranges = []
            if pending:
                start = pending[0]
                end = pending[0]
                for ch in pending[1:]:
                    if ch == end + 1:
                        end = ch
                    else:
                        ranges.append((start, end))
                        start = ch
                        end = ch
                ranges.append((start, end))

            range_strs = []
            for s, e in ranges[:10]:
                if s == e:
                    range_strs.append(str(s))
                else:
                    range_strs.append(f"{s}-{e}")
            print(f"  Ranges: {', '.join(range_strs)}{'...' if len(ranges) > 10 else ''}")

    return {
        "completed": num_completed,
        "in_progress": num_in_progress,
        "failed": num_failed,
        "pending": num_pending,
        "ready_to_build": len(ready_to_build),
        "total": total
    }


def list_chapters(category: str):
    """List chapters in a specific category."""
    status = load_status()

    if category == "completed":
        chapters = status.get("completed", [])
    elif category == "pending":
        chapters = status.get("pending", [])
    elif category == "failed":
        chapters = [f.get("chapter") for f in status.get("failed", [])]
    elif category == "in_progress":
        chapters = [int(ch) for ch in status.get("in_progress", {}).keys()]
    elif category == "ready":
        # Chapters with processed files but not completed
        pending = status.get("pending", [])
        chapters = [ch for ch in pending if get_chapter_processed_path(ch).exists()]
    else:
        print(f"Unknown category: {category}", file=sys.stderr)
        print("Valid categories: completed, pending, failed, in_progress, ready")
        sys.exit(1)

    print(f"{category.title()} chapters ({len(chapters)}):")
    for ch in sorted(chapters):
        print(ch)


def watch_status(interval: int = 5, verbose: bool = False):
    """Watch status with auto-refresh."""
    try:
        while True:
            clear_screen()
            display_status(verbose)
            print(f"\n[Refreshing every {interval}s. Press Ctrl+C to stop]")
            time.sleep(interval)
    except KeyboardInterrupt:
        print("\nStopped watching.")


def get_next_available() -> int | None:
    """Get the next available chapter to process."""
    status = load_status()
    pending = status.get("pending", [])
    in_progress = set(int(k) for k in status.get("in_progress", {}).keys())
    failed_chapters = set(f.get("chapter") for f in status.get("failed", []))

    for ch in sorted(pending):
        # Skip if already in progress
        if ch in in_progress:
            continue
        # Skip if has a processed file already (someone working on it)
        if get_chapter_processed_path(ch).exists():
            continue
        # Skip chapter 127 (missing input)
        if ch == 127:
            continue
        return ch
    return None


def claim_chapter(chapter_num: int, worker_name: str = "agent") -> bool:
    """Claim a chapter for processing. Returns True if successful."""
    status = load_status()

    # Check if already completed
    if chapter_num in status.get("completed", []):
        print(f"Chapter {chapter_num} is already completed.")
        return False

    # Check if already in progress
    in_progress = status.get("in_progress", {})
    if str(chapter_num) in in_progress:
        info = in_progress[str(chapter_num)]
        worker = info.get("worker", "unknown") if isinstance(info, dict) else info
        print(f"Chapter {chapter_num} is already claimed by {worker}.")
        return False

    # Check if processed file exists
    if get_chapter_processed_path(chapter_num).exists():
        print(f"Chapter {chapter_num} already has a processed file (may be in progress).")
        return False

    # Check if in pending
    if chapter_num not in status.get("pending", []):
        print(f"Chapter {chapter_num} is not in pending list.")
        return False

    # Claim it
    if "in_progress" not in status:
        status["in_progress"] = {}

    status["in_progress"][str(chapter_num)] = {
        "worker": worker_name,
        "started": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    }

    # Remove from pending
    if chapter_num in status["pending"]:
        status["pending"].remove(chapter_num)

    save_status(status)
    print(f"Successfully claimed chapter {chapter_num}.")
    print(f"Chunks file: work/chapter_{chapter_num}_chunks.json")
    print(f"Output to: work/chapter_{chapter_num}_processed.json")
    return True


def main():
    """Monitor processing progress."""
    parser = argparse.ArgumentParser(
        description="Monitor chapter processing progress"
    )
    parser.add_argument(
        "--watch",
        action="store_true",
        help="Auto-refresh display",
    )
    parser.add_argument(
        "--interval",
        type=int,
        default=5,
        help="Refresh interval in seconds (default: 5)",
    )
    parser.add_argument(
        "--list",
        type=str,
        metavar="CATEGORY",
        help="List chapters in category (completed, pending, failed, in_progress, ready)",
    )
    parser.add_argument(
        "--verbose", "-v",
        action="store_true",
        help="Show more details",
    )
    parser.add_argument(
        "--json",
        action="store_true",
        help="Output status as JSON",
    )
    parser.add_argument(
        "--next",
        action="store_true",
        help="Get next available chapter number",
    )
    parser.add_argument(
        "--claim",
        type=int,
        metavar="N",
        help="Claim chapter N for processing",
    )
    parser.add_argument(
        "--worker",
        type=str,
        default="agent",
        help="Worker name for claiming (default: agent)",
    )

    args = parser.parse_args()

    if args.next:
        ch = get_next_available()
        if ch:
            print(ch)
        else:
            print("No chapters available", file=sys.stderr)
            sys.exit(1)
    elif args.claim:
        success = claim_chapter(args.claim, args.worker)
        sys.exit(0 if success else 1)
    elif args.list:
        list_chapters(args.list)
    elif args.json:
        import json
        status = load_status()
        print(json.dumps(status, indent=2))
    elif args.watch:
        watch_status(args.interval, args.verbose)
    else:
        display_status(args.verbose)


if __name__ == "__main__":
    main()
