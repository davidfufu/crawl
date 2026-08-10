"""Re-segment chapter JSON files to have consistently sized segments.

Splits oversized segments (>max_words) into smaller ones of ~target_words,
preferring to break at Arabic punctuation boundaries.

Usage:
    python -m src.resegment                    # Fix all chapters
    python -m src.resegment --chapter 2        # Fix specific chapter
    python -m src.resegment --dry-run          # Preview without writing
"""

import argparse
import json
from pathlib import Path

# Arabic punctuation that makes good break points
BREAK_PUNCTUATION = set('،؛.؟!,;?')

TARGET_WORDS = 8
MAX_WORDS = 12
MIN_WORDS = 3


def find_break_point(words, start, end):
    """Find the best break point in words[start:end].

    Prefers breaking after words that end with punctuation.
    Falls back to breaking at target_words from start.
    """
    target = start + TARGET_WORDS

    # Search for punctuation break points near the target
    best = None
    best_dist = float('inf')

    for i in range(start + MIN_WORDS, min(end, start + MAX_WORDS + 1)):
        arabic = words[i - 1]['arabic']  # Check last char of previous word
        if arabic and arabic[-1] in BREAK_PUNCTUATION:
            dist = abs(i - target)
            if dist < best_dist:
                best = i
                best_dist = dist

    if best is not None:
        return best

    # No punctuation found — break at target size
    return min(target, end)


def resegment(words_list):
    """Split a list of words into properly sized segments."""
    if len(words_list) <= MAX_WORDS:
        return [words_list]

    segments = []
    pos = 0

    while pos < len(words_list):
        remaining = len(words_list) - pos

        if remaining <= MAX_WORDS:
            segments.append(words_list[pos:])
            break

        # If what's left after a break would be too small, take it all
        bp = find_break_point(words_list, pos, len(words_list))
        leftover = len(words_list) - bp
        if 0 < leftover < MIN_WORDS:
            # Extend this segment to include the leftover
            segments.append(words_list[pos:])
            break

        segments.append(words_list[pos:bp])
        pos = bp

    return segments


def process_chapter(chapter_path, dry_run=False):
    """Re-segment a single chapter file. Returns (before_stats, after_stats)."""
    with open(chapter_path, 'r', encoding='utf-8') as f:
        data = json.load(f)

    old_segments = data['segments']
    old_counts = [len(s['words']) for s in old_segments]

    # Check if this chapter needs re-segmenting
    needs_fix = any(c > MAX_WORDS for c in old_counts)
    if not needs_fix:
        return None  # Already fine

    new_segments = []
    for seg in old_segments:
        words = seg['words']
        for sub_words in resegment(words):
            new_segments.append({'words': sub_words})

    new_counts = [len(s['words']) for s in new_segments]

    before = {
        'segments': len(old_counts),
        'avg': sum(old_counts) / len(old_counts) if old_counts else 0,
        'max': max(old_counts) if old_counts else 0,
    }
    after = {
        'segments': len(new_counts),
        'avg': sum(new_counts) / len(new_counts) if new_counts else 0,
        'max': max(new_counts) if new_counts else 0,
    }

    if not dry_run:
        data['segments'] = new_segments
        with open(chapter_path, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=2)

    return before, after


def main():
    parser = argparse.ArgumentParser(description='Re-segment chapter JSON files')
    parser.add_argument('--chapter', type=int, help='Specific chapter number to fix')
    parser.add_argument('--dry-run', action='store_true', help='Preview without writing')
    parser.add_argument('--data-dir', default='output/data', help='Path to chapter data directory')
    args = parser.parse_args()

    data_dir = Path(args.data_dir)

    if args.chapter:
        files = [data_dir / f'chapter_{args.chapter}.json']
    else:
        files = sorted(data_dir.glob('chapter_*.json'),
                       key=lambda p: int(p.stem.split('_')[1]))

    fixed = 0
    for f in files:
        if not f.exists():
            print(f'  Not found: {f}')
            continue

        result = process_chapter(f, dry_run=args.dry_run)
        if result is None:
            continue

        before, after = result
        ch_num = f.stem.split('_')[1]
        action = '[DRY RUN] ' if args.dry_run else ''
        print(f'{action}Chapter {ch_num}: '
              f'{before["segments"]} segs (avg {before["avg"]:.1f}, max {before["max"]}) → '
              f'{after["segments"]} segs (avg {after["avg"]:.1f}, max {after["max"]})')
        fixed += 1

    if fixed == 0:
        print('All chapters already have properly sized segments.')
    else:
        print(f'\n{"Would fix" if args.dry_run else "Fixed"} {fixed} chapter(s).')


if __name__ == '__main__':
    main()
