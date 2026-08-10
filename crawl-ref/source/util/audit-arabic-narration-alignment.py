#!/usr/bin/env python3
"""List broad many-to-many mappings that need human word-alignment review."""

import argparse
import importlib.util
from pathlib import Path


ROOT = Path(__file__).parents[1] / "dat/narration/ar-JO-src"
COMPILER = Path(__file__).with_name("compile-arabic-narration.py")


def _load_compiler():
    spec = importlib.util.spec_from_file_location("arabic_narration_compiler", COMPILER)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def _pairs(segments):
    result = {}
    for segment in segments:
        pair = segment["g"], segment["w"]
        if all(pair):
            result.setdefault(pair, []).append(segment["t"])
    return result


def _group_segments(segments, group):
    return [segment for segment in segments if segment["g"] == group]


def _coarse_groups(entry):
    """Yield groups that use one word ID for separable-looking material.

    This is intentionally a review heuristic, not an error rule. It catches
    the bulk-processing defect where a sentence was divided into broad groups
    but every lexical item inside each group was left at w=1. The previous
    pair-only audit could be bypassed accidentally by selecting no file and
    did not make this group-level pattern explicit.
    """
    groups = sorted({segment["g"] for segment in entry["EN"]
                     if segment["g"]})
    for group in groups:
        english = _group_segments(entry["EN"], group)
        arabic = _group_segments(entry["AR"], group)
        positive_words = {
            segment["w"] for segment in english + arabic if segment["w"]
        }
        if positive_words != {1}:
            continue
        en_tokens = sum(len(segment["t"].strip().split())
                        for segment in english if segment["w"])
        ar_words = sum(1 for segment in arabic if segment["w"])
        if en_tokens > 1 and ar_words > 1:
            yield group, [segment["t"] for segment in english], \
                [segment["t"] for segment in arabic]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", type=Path, default=ROOT)
    parser.add_argument("--file", help="report only this source filename")
    parser.add_argument("--id-from", help="start at this entry ID (inclusive)")
    parser.add_argument("--id-to", help="stop at this entry ID (inclusive)")
    parser.add_argument("--neutral", action="store_true",
                        help="also list every AR w=0 segment for lexical review")
    parser.add_argument("--coarse", action="store_true",
                        help="also flag groups that use only w=1 for broad "
                             "material on both rows")
    args = parser.parse_args()
    compiler = _load_compiler()
    entries, errors = compiler._parse_files(args.source)
    if errors:
        for error in errors:
            print(f"ERROR: {error}")
        return 1
    requested_file = Path(args.file).name if args.file else None
    matching_entries = [
        entry for entry in entries
        if not requested_file
        or Path(entry["source"].split(":", 1)[0]).name == requested_file
    ]
    if requested_file and not matching_entries:
        requested_path = args.source / requested_file
        if requested_path.is_file():
            print("Review candidates: 0")
            return 0
        print(f"ERROR: no narration source named {requested_file}")
        return 2

    in_range = not args.id_from
    range_started = not args.id_from
    range_finished = False
    selected_entries = []
    for entry in matching_entries:
        if args.id_from and entry["id"] == args.id_from:
            in_range = True
            range_started = True
        if in_range:
            selected_entries.append(entry)
        if args.id_to and entry["id"] == args.id_to and in_range:
            range_finished = True
            break
    if args.id_from and not range_started:
        print(f"ERROR: start entry ID not found: {args.id_from}")
        return 2
    if args.id_to and not range_finished:
        print(f"ERROR: end entry ID not found after start: {args.id_to}")
        return 2

    count = 0
    for entry in selected_entries:
        filename = Path(entry["source"].split(":", 1)[0]).name
        english = _pairs(entry["EN"])
        arabic = _pairs(entry["AR"])
        for pair in sorted(english.keys() & arabic.keys()):
            en = english[pair]
            ar = arabic[pair]
            # One Arabic word may honestly contain several English words, and
            # several Arabic words may honestly express one English word. The
            # suspicious case is broad material on both sides: often valid,
            # but never safe to accept without a deliberate human decision.
            broad_english = len(en) > 1 or any(" " in text.strip() for text in en)
            if len(ar) > 1 and broad_english:
                print(f"{filename}:{entry['id']} {pair}: "
                      f"EN={en!r} AR={ar!r}")
                count += 1
        if args.coarse:
            for group, en, ar in _coarse_groups(entry):
                print(f"{filename}:{entry['id']} coarse g={group}: "
                      f"EN={en!r} AR={ar!r}")
                count += 1
        if args.neutral:
            for segment in entry["AR"]:
                if segment["g"] and not segment["w"]:
                    en_group = [item["t"] for item in entry["EN"]
                                if item["g"] == segment["g"]]
                    print(f"{filename}:{entry['id']} neutral g={segment['g']}: "
                          f"EN={en_group!r} AR={segment['t']!r}")
                    count += 1
    print(f"Review candidates: {count}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
