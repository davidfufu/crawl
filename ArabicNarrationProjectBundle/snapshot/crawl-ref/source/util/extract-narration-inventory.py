#!/usr/bin/env python3
"""Extract player-facing narration sources from C++ and Crawl text databases.

This is deliberately a lexical extractor rather than a fragile collection of
line-based regular expressions. It preserves source locations and expressions
for messages that are assembled dynamically, so those cases cannot silently
fall out of the translation workload.
"""

import argparse
import ast
import json
import re
from collections import Counter
from dataclasses import dataclass
from pathlib import Path


SOURCE_ROOT = Path(__file__).parents[1]
CPP_CALLS = {
    "mpr": 0,
    "mpr_nojoin": 1,
    "mprf": "first_string",
    "mprf_nojoin": "first_string",
    "mprf_nocap": "first_string",
    "simple_god_message": 0,
    "god_speaks": 1,
}
DATABASE_FILES = (
    "database/decorlines.txt",
    "database/godspeak.txt",
    "database/graffiti.txt",
    "database/insult.txt",
    "database/miscast.txt",
    "database/miscname.txt",
    "database/monflee.txt",
    "database/monspeak.txt",
    "database/monspell.txt",
    "database/shout.txt",
    "database/wpnnoise.txt",
)
SKIP_PARTS = {"contrib", "prebuilt", "catch2-tests"}


@dataclass
class Token:
    kind: str
    value: str
    start: int
    end: int
    line: int


def _consume_quoted(source, start, quote):
    cursor = start + 1
    while cursor < len(source):
        if source[cursor] == "\\":
            cursor += 2
        elif source[cursor] == quote:
            return cursor + 1
        else:
            cursor += 1
    return len(source)


def _consume_raw_string(source, start):
    marker = source.find("(", start)
    if marker == -1:
        return len(source)
    delimiter = source[start + 2 : marker]
    terminator = ")" + delimiter + '"'
    end = source.find(terminator, marker + 1)
    return len(source) if end == -1 else end + len(terminator)


def tokenize(source):
    tokens = []
    cursor = 0
    line = 1
    while cursor < len(source):
        char = source[cursor]
        if char.isspace():
            line += char == "\n"
            cursor += 1
            continue
        if source.startswith("//", cursor):
            end = source.find("\n", cursor + 2)
            cursor = len(source) if end == -1 else end
            continue
        if source.startswith("/*", cursor):
            end = source.find("*/", cursor + 2)
            end = len(source) if end == -1 else end + 2
            line += source.count("\n", cursor, end)
            cursor = end
            continue

        token_line = line
        prefix = re.match(r'(?:u8|u|U|L)?R"', source[cursor:])
        if prefix:
            end = _consume_raw_string(source, cursor + len(prefix.group()) - 2)
            tokens.append(Token("string", source[cursor:end], cursor, end,
                                token_line))
            line += source.count("\n", cursor, end)
            cursor = end
            continue
        prefix = re.match(r'(?:u8|u|U|L)?"', source[cursor:])
        if prefix:
            quote = cursor + len(prefix.group()) - 1
            end = _consume_quoted(source, quote, '"')
            tokens.append(Token("string", source[cursor:end], cursor, end,
                                token_line))
            line += source.count("\n", cursor, end)
            cursor = end
            continue
        if char == "'":
            end = _consume_quoted(source, cursor, "'")
            line += source.count("\n", cursor, end)
            cursor = end
            continue
        identifier = re.match(r"[A-Za-z_][A-Za-z_0-9]*", source[cursor:])
        if identifier:
            end = cursor + len(identifier.group())
            tokens.append(Token("identifier", identifier.group(), cursor,
                                end, token_line))
            cursor = end
            continue
        tokens.append(Token("punctuation", char, cursor, cursor + 1,
                            token_line))
        cursor += 1
    return tokens


def _matching_paren(tokens, opening):
    depth = 0
    for index in range(opening, len(tokens)):
        if tokens[index].value == "(":
            depth += 1
        elif tokens[index].value == ")":
            depth -= 1
            if depth == 0:
                return index
    return None


def _arguments(tokens, opening, closing):
    arguments = []
    start = opening + 1
    depth = 0
    for index in range(opening + 1, closing):
        value = tokens[index].value
        if value in "([{":
            depth += 1
        elif value in ")]}":
            depth -= 1
        elif value == "," and depth == 0:
            arguments.append(tokens[start:index])
            start = index + 1
    arguments.append(tokens[start:closing])
    return arguments


def _decode_cpp_string(token):
    value = token.value
    raw = re.match(r'(?:u8|u|U|L)?R"([^()]*)\((.*)\)\1"$', value,
                   re.DOTALL)
    if raw:
        return raw.group(2)
    value = re.sub(r"^(?:u8|u|U|L)", "", value)
    try:
        return ast.literal_eval(value)
    except (SyntaxError, ValueError):
        return value.strip('"')


def _message_argument(call, arguments):
    selector = CPP_CALLS[call]
    if isinstance(selector, int):
        return arguments[selector] if selector < len(arguments) else []
    for argument in arguments:
        if any(token.kind == "string" for token in argument):
            return argument
    return []


def _classify(argument):
    strings = [token for token in argument if token.kind == "string"]
    if not argument:
        return "dynamic", None
    template = "".join(_decode_cpp_string(token) for token in strings)
    non_strings = [
        token for token in argument
        if token.kind != "string" and token.value not in ("(", ")")
    ]
    if strings and not non_strings:
        return ("format" if "%" in template else "exact"), template
    if strings:
        return "constructed", template
    return "dynamic", None


def extract_cpp():
    records = []
    for path in sorted(SOURCE_ROOT.rglob("*")):
        if path.suffix not in (".cc", ".h"):
            continue
        if SKIP_PARTS.intersection(path.parts):
            continue
        source = path.read_text(encoding="utf-8", errors="replace")
        tokens = tokenize(source)
        for index, token in enumerate(tokens[:-1]):
            if token.kind != "identifier" or token.value not in CPP_CALLS:
                continue
            if tokens[index + 1].value != "(":
                continue
            closing = _matching_paren(tokens, index + 1)
            if closing is None:
                continue
            arguments = _arguments(tokens, index + 1, closing)
            argument = _message_argument(token.value, arguments)
            kind, template = _classify(argument)
            if argument:
                expression = source[argument[0].start:argument[-1].end]
            else:
                expression = ""
            records.append({
                "source": str(path.relative_to(SOURCE_ROOT)),
                "line": token.line,
                "call": token.value,
                "kind": kind,
                "template": template,
                "expression": expression,
            })
    return records


def _database_blocks(path):
    block = []
    for line in path.read_text(encoding="utf-8").splitlines():
        if line == "%%%%":
            if block:
                yield block
            block = []
        else:
            block.append(line)
    if block:
        yield block


LUA_RETURN_RE = re.compile(
    r"\breturn\s+(\"(?:\\.|[^\"\\])*\"|'(?:\\.|[^'\\])*')"
)


def _database_text(block):
    """Yield actual database alternatives, excluding weights and Lua code."""
    meaningful = [
        line for line in block
        if line.strip() and not line.lstrip().startswith("#")
    ]
    if len(meaningful) < 2:
        return None, []
    key = meaningful[0].strip()
    alternatives = []
    in_lua = False
    for raw in meaningful[1:]:
        line = raw.strip()
        if line == "{{":
            in_lua = True
            continue
        if line == "}}":
            in_lua = False
            continue
        if in_lua:
            for match in LUA_RETURN_RE.finditer(line):
                try:
                    text = ast.literal_eval(match.group(1))
                except (SyntaxError, ValueError):
                    continue
                if text != "__NONE":
                    alternatives.append((text, "lua_return"))
            continue
        if re.fullmatch(r"w:\d+", line):
            continue
        if re.fullmatch(r"@[^@]+@", line) or line == "__NONE":
            continue
        line = re.sub(r"^(?:VISUAL|SOUND):", "", line)
        if line:
            alternatives.append((line, "fragment" if key.startswith("_")
                                      else "message"))
    return key, alternatives


def extract_databases():
    records = []
    for relative in DATABASE_FILES:
        path = SOURCE_ROOT / "dat" / relative
        for block in _database_blocks(path):
            key, alternatives = _database_text(block)
            if not key:
                continue
            for text, role in alternatives:
                records.append({
                    "source": str(path.relative_to(SOURCE_ROOT)),
                    "key": key,
                    "role": role,
                    "kind": ("template" if "@" in text or "[" in text
                             else "exact"),
                    "template": text,
                })
    return records


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--output", type=Path,
        default=SOURCE_ROOT / "dat/narration/ar-JO-source-inventory.json",
    )
    args = parser.parse_args()
    cpp = extract_cpp()
    databases = extract_databases()
    result = {
        "description": "Generated exhaustive Arabic narration workload",
        "cpp": cpp,
        "databases": databases,
        "summary": {
            "cpp_records": len(cpp),
            "cpp_kinds": dict(sorted(Counter(r["kind"] for r in cpp).items())),
            "database_records": len(databases),
            "database_kinds": dict(sorted(
                Counter(r["kind"] for r in databases).items()
            )),
        },
    }
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(
        json.dumps(result, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    print(json.dumps(result["summary"], indent=2))


if __name__ == "__main__":
    main()
