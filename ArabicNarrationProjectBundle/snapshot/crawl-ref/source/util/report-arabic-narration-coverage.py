#!/usr/bin/env python3
"""Report conservative catalog coverage against the extracted source inventory."""

import argparse
import importlib.util
import json
from collections import Counter
from pathlib import Path


SOURCE = Path(__file__).parents[1] / "dat/narration/ar-JO-src"
INVENTORY = Path(__file__).parents[1] / "dat/narration/ar-JO-source-inventory.json"
COMPILER = Path(__file__).with_name("compile-arabic-narration.py")


def _compiler():
    spec = importlib.util.spec_from_file_location("arabic_compiler", COMPILER)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", type=Path, default=SOURCE)
    parser.add_argument("--inventory", type=Path, default=INVENTORY)
    parser.add_argument("--by-file", action="store_true")
    parser.add_argument(
        "--catalog-orphans",
        action="store_true",
        help=("list exact catalog entries whose reconstructed English does "
              "not occur verbatim in the extracted C++/database inventory; "
              "this is an audit because deliberately enumerated dynamic "
              "variants can also appear here"),
    )
    args = parser.parse_args()
    compiler = _compiler()
    entries, errors = compiler._parse_files(args.source)
    if errors:
        raise SystemExit("\n".join(errors))
    exact = {compiler._plain(entry["EN"]) for entry in entries
             if "PATTERN" not in entry and "TEMPLATE" not in entry}
    inventory = json.loads(args.inventory.read_text(encoding="utf-8"))
    cpp = [record for record in inventory["cpp"]
           if record["kind"] == "exact" and record.get("template")]
    database = [record for record in inventory["databases"]
                if record.get("role") in {"message", "lua_return"}]
    source_text = {
        record["template"] for record in inventory["cpp"]
        if record.get("template")
    } | {
        record["template"] for record in inventory["databases"]
        if record.get("template")
    }
    print(f"authored catalog entries: {len(entries)}")
    print(f"C++ exact raw candidates: {len({r['template'] for r in cpp})}")
    print(f"C++ exact text matches: {len({r['template'] for r in cpp} & exact)}")
    db_unique = {record["template"] for record in database}
    print(f"database message/template candidates: {len(db_unique)}")
    print(f"database exact text matches: {len(db_unique & exact)}")
    print("Note: raw candidates include out-of-scope channels; regex/template "
          "coverage is intentionally not credited as an exact-text match.")
    if args.by_file:
        remaining = Counter(record["source"] for record in cpp
                            if record["template"] not in exact)
        for source, count in remaining.most_common():
            print(f"{count:4}  {source}")
    if args.catalog_orphans:
        orphans = [
            entry for entry in entries
            if "PATTERN" not in entry and "TEMPLATE" not in entry
            and compiler._plain(entry["EN"]) not in source_text
        ]
        print(f"exact catalog entries absent from raw inventory: {len(orphans)}")
        for entry in orphans:
            source_file = Path(entry["source"].rsplit(":", 1)[0]).name
            print(f"{source_file}:{entry['id']}\t"
                  f"{compiler._plain(entry['EN'])!r}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
