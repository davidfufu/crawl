#!/usr/bin/env python3
"""Compile and validate hand-authored Arabic narration alignment sources."""

import argparse
import json
import re
import sys
import unicodedata
from collections import defaultdict
from pathlib import Path


SOURCE_ROOT = Path(__file__).parents[1] / "dat/narration/ar-JO-src"
OUTPUT = Path(__file__).parents[1] / "dat/narration/ar-JO.json"
MARK_RE = re.compile(r"\{([0-9]+)(?:\.([0-9]+))?\|")
CAPTURE_RE = re.compile(r"(?<!\\)\{([1-9][0-9]*)\}")
DATABASE_TOKEN_RE = re.compile(r"@[^@]+@|\[[^\]]+\]")
ARABIC_MARKS = set(range(0x0610, 0x061B)) | set(range(0x064B, 0x0660))
PRESENTATION_RANGES = ((0xFB50, 0xFDFF), (0xFE70, 0xFEFF))


class SourceError(Exception):
    pass


def _unescape(text):
    result = []
    index = 0
    while index < len(text):
        if text[index] == "\\" and index + 1 < len(text):
            result.append(text[index + 1])
            index += 2
        else:
            result.append(text[index])
            index += 1
    return "".join(result)


def _find_close(text, start):
    escaped = False
    nested = 0
    for index in range(start, len(text)):
        char = text[index]
        if escaped:
            escaped = False
        elif char == "\\":
            escaped = True
        elif char == "{":
            nested += 1
        elif char == "}":
            if nested:
                nested -= 1
            else:
                return index
    return -1


def parse_alignment(value, location):
    segments = []
    position = 0
    while position < len(value):
        match = MARK_RE.search(value, position)
        if not match:
            if value[position:]:
                raise SourceError(f"{location}: text outside an alignment marker")
            break
        separator = value[position:match.start()]
        if segments and not separator.isspace() and separator != "":
            raise SourceError(f"{location}: only whitespace may separate markers")
        if not segments and separator:
            raise SourceError(f"{location}: leading whitespace is not allowed")
        close = _find_close(value, match.end())
        if close < 0:
            raise SourceError(f"{location}: unclosed alignment marker")
        group = int(match.group(1))
        word = int(match.group(2) or 1)
        if group == 0 and word != 0:
            raise SourceError(f"{location}: g=0 requires w=0")
        text = _unescape(value[match.end():close])
        if not text:
            raise SourceError(f"{location}: empty segment")
        segments.append({"g": group, "w": word, "t": text,
                         "sp": separator if segments else ""})
        position = close + 1
    if not segments:
        raise SourceError(f"{location}: line has no aligned segments")
    return segments


def _parse_files(root):
    entries = []
    errors = []
    files = sorted(root.glob("*.align"))
    if not files:
        return [], [f"no .align files found under {root}"]
    for path in files:
        current = None
        for line_number, raw in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
            line = raw.rstrip("\r")
            location = f"{path}:{line_number}"
            if not line or line.startswith("//"):
                continue
            if line.startswith("#"):
                if current:
                    entries.append(current)
                entry_id = line[1:].strip()
                current = {"id": entry_id, "source": location}
                continue
            if current is None:
                errors.append(f"{location}: field before entry ID")
                continue
            field, separator, value = line.partition(":")
            if not separator or field not in {
                "PATTERN", "TEMPLATE", "KEY", "EN", "AR", "LA", "FLAT"
            }:
                errors.append(f"{location}: unknown or malformed field")
                continue
            if field in current:
                errors.append(f"{location}: duplicate {field} field")
                continue
            value = value[1:] if value.startswith(" ") else value
            if field == "FLAT":
                if value != "y":
                    errors.append(f"{location}: FLAT must be 'y'")
                current["FLAT"] = "y"
                continue
            try:
                current[field] = (parse_alignment(value, location)
                                  if field in {"EN", "AR", "LA"} else value)
            except SourceError as exc:
                errors.append(str(exc))
        if current:
            entries.append(current)
    return entries, errors


def _parse_terms(root):
    terms = []
    errors = []
    paths = sorted(root.glob("*.terms"))
    if (root / "terms.tsv").exists():
        paths.insert(0, root / "terms.tsv")
    for path in paths:
        for line_number, raw in enumerate(
            path.read_text(encoding="utf-8").splitlines(), 1
        ):
            if not raw or raw.startswith("#"):
                continue
            fields = raw.split("\t")
            if len(fields) != 3 or not fields[0]:
                errors.append(
                    f"{path}:{line_number}: expected three tab-separated "
                    "fields with non-empty English"
                )
                continue
            terms.append({"english": fields[0], "arabic": fields[1],
                          "romanization": fields[2],
                          "source": f"{path}:{line_number}"})
    return terms, errors


def _plain(segments):
    return "".join(segment["sp"] + segment["t"] for segment in segments)


def _database_pattern(template):
    """Return regex, lookup key, and source-token capture mapping."""
    def regex_escape(text):
        # std::regex uses ECMAScript syntax and does not accept every escape
        # emitted by Python's re.escape (notably escaped literal spaces).
        return re.sub(r"([.^$|()\[\]{}*+?\\])", r"\\\1", text)

    pieces = []
    captures = {}
    position = 0
    number = 0
    matches = list(DATABASE_TOKEN_RE.finditer(template))
    for match in matches:
        pieces.append(regex_escape(template[position:match.start()]))
        token = match.group()
        number += 1
        captures.setdefault(token, number)
        if token.startswith("["):
            alternatives = token[1:-1].split("|")
            pieces.append("(" + "|".join(
                regex_escape(value) for value in alternatives
            ) + ")")
        else:
            # Database conjugation tokens are suffixes such as "s" or the
            # empty string. They carry no Arabic text but still need a capture
            # so English reconstruction remains exact.
            pieces.append("(.*?)" if token.endswith("_conj@") else "(.+?)")
        position = match.end()
    pieces.append(regex_escape(template[position:]))
    leading = template[:matches[0].start()] if matches else template
    leading = leading.lstrip()
    if matches:
        whitespace = re.search(r"\s", leading)
        key = leading[:whitespace.start()] if whitespace else ""
    else:
        key = leading.split(" ", 1)[0] if leading else ""
    return "^" + "".join(pieces) + "$", key, captures


def _replace_database_tokens(segments, captures):
    replaced = []
    for segment in segments:
        copy = dict(segment)
        copy["t"] = DATABASE_TOKEN_RE.sub(
            lambda match: "{" + str(captures[match.group()]) + "}",
            copy["t"],
        )
        replaced.append(copy)
    return replaced


def _has_presentation_forms(text):
    return any(start <= ord(char) <= end
               for char in text for start, end in PRESENTATION_RANGES)


def _positive_ids(segments):
    groups = {segment["g"] for segment in segments if segment["g"]}
    words = {(segment["g"], segment["w"]) for segment in segments
             if segment["g"] and segment["w"]}
    return groups, words


def _validate(entries, terms, initial_errors):
    errors = list(initial_errors)
    ids = set()
    exact = set()
    patterns = set()
    for entry in entries:
        label = f"{entry.get('source', '?')} ({entry.get('id')!r})"
        entry_id = entry.get("id", "")
        if not re.fullmatch(r"[a-z0-9][a-z0-9_]*", entry_id):
            errors.append(f"{label}: ID must be lowercase snake_case")
        elif entry_id in ids:
            errors.append(f"{label}: duplicate ID")
        ids.add(entry_id)
        for field in ("EN", "AR", "LA"):
            if field not in entry:
                errors.append(f"{label}: missing {field}")
        if any(field not in entry for field in ("EN", "AR", "LA")):
            continue
        if "PATTERN" in entry and "TEMPLATE" in entry:
            errors.append(f"{label}: use PATTERN or TEMPLATE, not both")
        if "TEMPLATE" in entry:
            template = entry["TEMPLATE"]
            if _plain(entry["EN"]) != template:
                errors.append(f"{label}: EN must reconstruct TEMPLATE exactly")
            pattern, inferred_key, token_captures = _database_pattern(template)
            entry["PATTERN"] = pattern
            if "KEY" not in entry:
                entry["KEY"] = inferred_key
            for field in ("EN", "AR", "LA"):
                tokens = DATABASE_TOKEN_RE.findall(_plain(entry[field]))
                unknown = [token for token in tokens
                           if token not in token_captures]
                if unknown:
                    errors.append(
                        f"{label}: {field} uses unknown template token {unknown[0]}"
                    )
                else:
                    entry[field] = _replace_database_tokens(
                        entry[field], token_captures
                    )
        if ("PATTERN" in entry) != ("KEY" in entry):
            errors.append(f"{label}: PATTERN and KEY must appear together")
        capture_count = 0
        if "PATTERN" in entry:
            try:
                capture_count = re.compile(entry["PATTERN"]).groups
            except re.error as exc:
                errors.append(f"{label}: invalid PATTERN: {exc}")
            pattern_key = (entry.get("KEY"), entry["PATTERN"])
            if pattern_key in patterns:
                errors.append(f"{label}: duplicate runtime pattern and key")
            patterns.add(pattern_key)
        else:
            english = _plain(entry["EN"])
            if english in exact:
                errors.append(f"{label}: duplicate exact English lookup text")
            exact.add(english)

        ar_shape = [(s["g"], s["w"]) for s in entry["AR"]]
        la_shape = [(s["g"], s["w"]) for s in entry["LA"]]
        if ar_shape != la_shape:
            errors.append(f"{label}: AR and LA (g,w) sequences differ")
        if [s["sp"] for s in entry["AR"]] != [s["sp"] for s in entry["LA"]]:
            errors.append(f"{label}: AR and LA whitespace sequences differ")

        en_groups, en_words = _positive_ids(entry["EN"])
        ar_groups, ar_words = _positive_ids(entry["AR"])
        if en_groups != ar_groups:
            errors.append(f"{label}: nonzero groups are not closed across rows")
        if en_words != ar_words:
            errors.append(f"{label}: nonzero word IDs are not closed across rows")
        groups = en_groups | ar_groups
        if groups and groups != set(range(1, max(groups) + 1)):
            errors.append(f"{label}: group IDs must be contiguous from 1")
        for group in groups:
            words = {word for g, word in en_words | ar_words if g == group}
            if words and words != set(range(1, max(words) + 1)):
                errors.append(f"{label}: word IDs in group {group} must be contiguous")

        for field in ("EN", "AR", "LA"):
            for segment_number, segment in enumerate(entry[field], 1):
                segment_label = f"{label}, {field} segment {segment_number}"
                for capture in CAPTURE_RE.findall(segment["t"]):
                    if int(capture) > capture_count:
                        errors.append(f"{segment_label}: capture {capture} exceeds pattern groups")
        for segment_number, segment in enumerate(entry["AR"], 1):
            text = segment["t"]
            segment_label = f"{label}, AR segment {segment_number}"
            if _has_presentation_forms(text):
                errors.append(f"{segment_label}: contains presentation forms")
            if unicodedata.normalize("NFC", text) != text:
                errors.append(f"{segment_label}: is not NFC-normalized")
            letters = [char for char in text if 0x0621 <= ord(char) <= 0x06D3]
            if letters and not any(ord(char) in ARABIC_MARKS for char in text):
                errors.append(f"{segment_label}: Arabic word has no tashkeel")
            visible = CAPTURE_RE.sub("X", text)
            if len(visible.split()) > 1:
                errors.append(f"{segment_label}: contains more than one orthographic word")
    term_keys = set()
    for term in terms:
        label = term["source"]
        key = " ".join(term["english"].split())
        if key in term_keys:
            errors.append(f"{label}: duplicate normalized English term")
        term_keys.add(key)
        arabic = term["arabic"]
        if _has_presentation_forms(arabic):
            errors.append(f"{label}: Arabic term contains presentation forms")
        if unicodedata.normalize("NFC", arabic) != arabic:
            errors.append(f"{label}: Arabic term is not NFC-normalized")
        if any(0x0621 <= ord(char) <= 0x06D3 for char in arabic) \
                and not any(ord(char) in ARABIC_MARKS for char in arabic):
            errors.append(f"{label}: Arabic term has no tashkeel")
    return errors


def _runtime(entries, terms):
    output_entries = []
    for entry in entries:
        compiled = {"id": entry["id"]}
        if "PATTERN" in entry:
            compiled["english_pattern"] = entry["PATTERN"]
            compiled["key"] = entry["KEY"]
        else:
            compiled["english"] = _plain(entry["EN"])
        compiled["columns"] = {
            "english": entry["EN"],
            "arabic": entry["AR"],
            "romanization": entry["LA"],
        }
        if "FLAT" in entry:
            compiled["flat"] = True
        output_entries.append(compiled)
    return {
        "locale": "ar-JO",
        "dialect": "Jordanian Levantine Arabic",
        "romanization": "learner-friendly Latin with macrons and Arabic consonant marks",
        "alignment": "two-level semantic group and word correspondence IDs",
        "terms": [{key: value for key, value in term.items() if key != "source"}
                  for term in terms],
        "entries": output_entries,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", type=Path, default=SOURCE_ROOT)
    parser.add_argument("--output", type=Path, default=OUTPUT)
    parser.add_argument("--check", action="store_true",
                        help="validate without writing runtime JSON")
    args = parser.parse_args()
    entries, parse_errors = _parse_files(args.source)
    terms, term_errors = _parse_terms(args.source)
    errors = _validate(entries, terms, parse_errors + term_errors)
    if errors:
        for error in errors:
            print(f"ERROR: {error}", file=sys.stderr)
        return 1
    if not args.check:
        document = json.dumps(_runtime(entries, terms), ensure_ascii=False, indent=2) + "\n"
        args.output.write_text(document, encoding="utf-8")
        print(f"Wrote {len(entries)} entries to {args.output}")
    else:
        print(f"Valid Arabic narration sources: {len(entries)} entries")
    return 0


if __name__ == "__main__":
    sys.exit(main())
