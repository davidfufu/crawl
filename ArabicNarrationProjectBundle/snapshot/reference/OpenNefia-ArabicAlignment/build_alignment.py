#!/usr/bin/env python3
"""
Build Arabic_Dialogue_Align.json from Arabic_Dialogue_Align.txt,
validating it against Arabic_Dialogue_Review.txt.

Two alignment levels:
  g (phrase) -> shared colored UNDERLINE across the AR / LA / EN columns
  w (word)   -> per-word TEXT COLOR inside a phrase, where a 1:1 match exists

Markup is {g.k|text}. `k` is the word index WITHIN phrase g and may be omitted
(defaults to 1, i.e. the phrase is a single word unit). k == 0 means the word
has no counterpart in the other columns: it renders in the neutral text color
but is still covered by the phrase underline.

The builder turns each (g, k) pair into an entry-local sequential word id `w`,
numbered in English reading order, so a client can cycle a palette on `w` the
same way it already does on `g`.

Usage:  python3 build_alignment.py [--dir DIR]

Exits non-zero and prints every failure if any invariant breaks.
See Arabic_Dialogue_ALIGNMENT_SPEC.md.
"""

import argparse
import json
import os
import re
import sys

SEG_RE = re.compile(r"\{(\d+)(?:\.(\d+))?\|([^{}]*)\}")
RESTORED = " [RESTORED]"


def read_triples(path):
    """Return [(en, ar, la), ...] in file order."""
    out, cur = [], {}
    with open(path, encoding="utf-8") as fh:
        for raw in fh:
            line = raw.rstrip("\n")
            for tag in ("EN", "AR", "LA"):
                if line.startswith(tag + ": "):
                    cur[tag] = line[len(tag) + 2:]
            if len(cur) == 3:
                out.append((cur["EN"], cur["AR"], cur["LA"]))
                cur = {}
    if cur:
        sys.stderr.write(f"{path}: trailing incomplete entry {cur!r}\n")
    return out


def parse_segments(line, where, errors):
    """Return [(g, k, text, sp)]. sp = a space precedes this segment."""
    segs, pos = [], 0
    for m in SEG_RE.finditer(line):
        gap = line[pos:m.start()]
        if gap not in ("", " "):
            errors.append(f"{where}: illegal gap {gap!r} before segment {m.group(0)!r}")
        g = int(m.group(1))
        k = 1 if m.group(2) is None else int(m.group(2))
        if g == 0 and k != 1:
            errors.append(f"{where}: unaligned phrase must not carry a word index: {m.group(0)!r}")
        segs.append((g, k, m.group(3), gap == " "))
        pos = m.end()
    tail = line[pos:]
    if tail:
        errors.append(f"{where}: trailing text outside any segment: {tail!r}")
    if not segs:
        errors.append(f"{where}: no segments parsed from {line!r}")
    return segs


def join(segs):
    return "".join((" " if sp else "") + t for _, _, t, sp in segs)


def word_keys(segs):
    """Ordered distinct (g, k) with g != 0 and k != 0."""
    seen, out = set(), []
    for g, k, _, _ in segs:
        if g and k and (g, k) not in seen:
            seen.add((g, k))
            out.append((g, k))
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dir", default=os.path.dirname(os.path.abspath(__file__)))
    args = ap.parse_args()

    review_p = os.path.join(args.dir, "Arabic_Dialogue_Review.txt")
    align_p = os.path.join(args.dir, "Arabic_Dialogue_Align.txt")
    out_p = os.path.join(args.dir, "Arabic_Dialogue_Align.json")

    review = read_triples(review_p)
    align = read_triples(align_p)

    errors = []
    if len(review) != len(align):
        errors.append(
            f"entry count mismatch: review has {len(review)}, align has {len(align)}"
        )

    entries = []
    split_phrases = 0
    for i, (a, r) in enumerate(zip(align, review), start=1):
        a_en, a_ar, a_la = a
        r_en, r_ar, r_la = r
        restored = r_en.endswith(RESTORED)
        if restored:
            r_en = r_en[: -len(RESTORED)]

        segs = {}
        for tag, aline in (("en", a_en), ("ar", a_ar), ("la", a_la)):
            segs[tag] = parse_segments(aline, f"#{i} {tag.upper()}", errors)

        # 1. text fidelity vs the review sheet
        for tag, expect in (("en", r_en), ("ar", r_ar), ("la", r_la)):
            got = join(segs[tag])
            if got != expect:
                errors.append(
                    f"#{i} {tag.upper()}: text does not match review sheet\n"
                    f"    align : {got!r}\n"
                    f"    review: {expect!r}"
                )

        # 2. AR and LA are structurally identical, at BOTH levels
        sig_ar = [(g, k) for g, k, _, _ in segs["ar"]]
        sig_la = [(g, k) for g, k, _, _ in segs["la"]]
        if sig_ar != sig_la:
            errors.append(
                f"#{i}: AR/LA (phrase, word) sequences differ\n"
                f"    AR: {sig_ar}\n    LA: {sig_la}"
            )

        # 3. phrase closure
        p_en = {g for g, _, _, _ in segs["en"] if g}
        p_ar = {g for g, _, _, _ in segs["ar"] if g}
        if p_en != p_ar:
            errors.append(
                f"#{i}: phrase sets differ\n"
                f"    EN only: {sorted(p_en - p_ar)}\n"
                f"    AR only: {sorted(p_ar - p_en)}"
            )

        # 4. phrase ids contiguous 1..N
        allp = sorted(p_en | p_ar)
        if allp != list(range(1, len(allp) + 1)):
            errors.append(f"#{i}: phrase ids not contiguous from 1: {allp}")

        # 5. word closure, per phrase
        w_en, w_ar = word_keys(segs["en"]), word_keys(segs["ar"])
        if set(w_en) != set(w_ar):
            errors.append(
                f"#{i}: word keys differ\n"
                f"    EN only: {sorted(set(w_en) - set(w_ar))}\n"
                f"    AR only: {sorted(set(w_ar) - set(w_en))}"
            )

        # 6. within each phrase, word indices contiguous 1..M
        byphrase = {}
        for g, k in set(w_en) | set(w_ar):
            byphrase.setdefault(g, set()).add(k)
        for g, ks in sorted(byphrase.items()):
            if sorted(ks) != list(range(1, len(ks) + 1)):
                errors.append(f"#{i} phrase {g}: word indices not contiguous: {sorted(ks)}")
            if len(ks) > 1:
                split_phrases += 1

        # entry-local word ids, numbered in English reading order
        wid = {key: n for n, key in enumerate(w_en, start=1)}

        def emit(col):
            return [
                {"g": g, "w": wid.get((g, k), 0) if g and k else 0, "t": t, "sp": sp}
                for g, k, t, sp in segs[col]
            ]

        entries.append(
            {
                "i": i,
                "restored": restored,
                "en": emit("en"),
                "ar": emit("ar"),
                "la": emit("la"),
                "groups": allp,
                "words": sorted(wid.values()),
            }
        )

    if errors:
        print(f"FAIL: {len(errors)} problem(s)\n")
        for e in errors:
            print(e)
        return 1

    doc = {"version": 2, "entryCount": len(entries), "entries": entries}
    with open(out_p, "w", encoding="utf-8") as fh:
        json.dump(doc, fh, ensure_ascii=False, indent=1)
        fh.write("\n")

    seg_total = sum(len(e["en"]) + len(e["ar"]) + len(e["la"]) for e in entries)
    print(
        f"OK  entries={len(entries)}  segments={seg_total}  "
        f"restored={sum(1 for e in entries if e['restored'])}  "
        f"phrases_split_into_words={split_phrases}"
    )
    print(f"    wrote {out_p}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
