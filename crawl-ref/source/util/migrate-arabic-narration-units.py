#!/usr/bin/env python3
"""One-time migration from the original unit JSON to two-level .align text."""

import argparse
import json
from pathlib import Path


def escaped(text):
    # Capture placeholders remain markup inside an aligned segment.
    text = text.replace("\\", "\\\\").replace("|", "\\|")
    return text


def marked(group, word, text):
    return f"{{{group}.{word}|{escaped(text)}}}"


def aligned_entry(entry):
    english = []
    arabic = []
    latin = []
    for group, unit in enumerate(entry["units"], 1):
        en_words = unit["english"].split(" ")
        ar_words = unit["arabic"].split(" ")
        la_words = unit["romanization"].split(" ")
        assert len(ar_words) == len(la_words), entry["id"]
        if len(en_words) == len(ar_words):
            english.extend(marked(group, word, text)
                           for word, text in enumerate(en_words, 1))
            arabic.extend(marked(group, word, text)
                          for word, text in enumerate(ar_words, 1))
            latin.extend(marked(group, word, text)
                         for word, text in enumerate(la_words, 1))
        else:
            # Preserve an honest phrase correspondence instead of inventing
            # word matches. Repeated IDs explicitly allow many-to-one.
            english.append(marked(group, 1, unit["english"]))
            arabic.extend(marked(group, 1, text) for text in ar_words)
            latin.extend(marked(group, 1, text) for text in la_words)
    lines = [f"# {entry['id']}"]
    if "english_pattern" in entry:
        lines.extend((f"PATTERN: {entry['english_pattern']}",
                      f"KEY: {entry.get('key', '')}"))
    lines.extend(("EN: " + " ".join(english),
                  "AR: " + " ".join(arabic),
                  "LA: " + " ".join(latin)))
    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    data = json.loads(args.input.read_text(encoding="utf-8"))
    result = "\n\n".join(aligned_entry(entry) for entry in data["entries"])
    args.output.write_text(result + "\n", encoding="utf-8")
    print(f"Migrated {len(data['entries'])} entries to {args.output}")


if __name__ == "__main__":
    main()
