# Architecture

## Overview

The implementation inserts a narration transformation at Crawl's shared message stream. It does not modify individual gameplay systems or map rendering. English gameplay code continues to emit ordinary messages. The narration layer normalizes each eligible message, resolves an exact or dynamic catalog entry, expands reviewed substitutions, shapes Arabic for Crawl's cell renderer, applies synchronized formatting, and returns one three-line message unit.

```text
Gameplay subsystem
    |
    | mpr / mprf / god_speaks / related message call
    v
message.cc::_mpr
    |
    | render_arabic_narration(message, channel, output)
    v
Eligibility gate ---------------------------------- ineligible --> original message
    |
    v
Load narration/ar-JO.json once per process/catalog path
    |
    +--> exact normalized-English lookup
    |
    +--> keyed regex/template lookup + captures
    |
    +--> missing placeholder + missing-message log
    v
Expand captures through reviewed term glossary
    |
    v
Arabic logical Unicode -> contextual presentation forms -> visual RTL cell order
    |
    v
Style each segment using (semantic group, word ID)
    |
    v
Arabic row\nRomanization row\nOriginal English row
    |
    v
Normal Crawl message buffer (joining disabled for the three-line unit)
```

## Runtime integration points

### Options

`options.h` adds:

- `arabic_narration`: master enable switch;
- `arabic_narration_log_missing`: write untranslated eligible lines once;
- `arabic_narration_file`: runtime catalog path.

`initfile.cc` registers defaults:

```text
arabic_narration = false
arabic_narration_log_missing = true
arabic_narration_file = narration/ar-JO.json
```

`docs/options_guide.txt` documents these options.

### Message interception

`message.cc::_mpr` calls `render_arabic_narration` after Crawl's capitalization/language filtering and before the message enters the buffer. When narration succeeds, the returned three-line string replaces the original single line. Message joining is disabled for narrated units so adjacent short messages cannot collapse into the three-row block.

### Channel eligibility

The renderer currently excludes these channels:

- `MSGCH_PROMPT`
- `MSGCH_EQUIPMENT`
- `MSGCH_FLOOR_ITEMS`
- `MSGCH_EXAMINE`
- `MSGCH_EXAMINE_FILTER`
- `MSGCH_DIAGNOSTICS`
- `MSGCH_ERROR`
- `MSGCH_DGL_MESSAGE`

All other channels are eligible once a game has started. This is intentionally centralized, but the allow/deny policy may still need refinement after real playtesting because channel classification is broader than semantic context.

## Catalog loading and matching

`narration-arabic.cc` loads JSON from `Options.arabic_narration_file` through Crawl's data-file lookup. Loading is attempted once for a given configured path. The loader creates:

- an exact-English hash map;
- pattern entries grouped by a first-word lookup key;
- a normalized English-to-Arabic/romanization term glossary.

Before lookup, formatted tags are stripped and whitespace is collapsed. Exact lookup uses the complete normalized English string. Pattern lookup first checks entries keyed by the first English word, then unkeyed entries, and applies `std::regex_match` to the full message.

## Dynamic messages

Editable source records can declare `PATTERN`/`KEY` or a Crawl database `TEMPLATE`. The compiler converts database `@token@` and `[choice|choice]` syntax into regex captures. Captured runtime text is expanded separately for each row:

- the English row preserves captured English;
- Arabic and romanization use reviewed exact glossary mappings;
- numeric captures may pass through;
- optional English conjugation suffixes can map to empty Arabic and romanization;
- an unsafe or unmapped dynamic family should be excluded rather than leak English into the Arabic row.

## Arabic shaping and RTL strategy

Crawl's console and local Tiles message rendering do not provide a complete Unicode shaping and bidirectional engine. The renderer therefore implements a focused cell-rendering transformation:

1. source Arabic remains normal logical-order Unicode;
2. letters are grouped with their combining tashkeel marks;
3. contextual isolated/final/initial/medial presentation forms are chosen;
4. embedded Latin and numeric runs are protected;
5. the visual Arabic run is reversed for left-to-right cell drawing;
6. Arabic source order is never manually reversed in `.align` files.

The shaping table covers standard Arabic letters plus Persian/Levantine-use letters present in the catalog. This is purpose-built and should be tested against every letter and mixed-direction case used by translations.

## Three-row rendering

The renderer builds rows in this order:

1. Arabic, with visual segment order reversed;
2. romanization, logical left-to-right order;
3. English, logical left-to-right order.

Correspondence is ID-based, not array-position-based. Arabic can reorder noun/adjective and construct-state material while retaining the same semantic colors as the corresponding English and romanization.

## Color model

The catalog uses two alignment levels:

- semantic group `g`: rendered through a subtle dark background channel;
- fine word ID `w` inside that group: rendered with a shared foreground tint.

Seven foreground colors cycle for nonzero correspondence IDs. `w=0` receives neutral light-grey foreground within the phrase background. A zero group is fully unaligned. Crawl does not expose a portable underline across both console and Tiles, so the implementation adapted the OpenNefia two-level idea to background + foreground formatting.

## Missing translation behavior

An eligible unmatched message renders:

```text
مَا فِي تَرْجَمَة لِهَالسَّطْر لِسَّا.
mā fī tarjame la-hal-saṭr lissa.
<original English>
```

This Arabic sentence means that no translation exists for the line yet. It is a placeholder, not a translation of the English message. This distinction was explicitly discovered during early testing.

When enabled, the English message is appended once per process to:

`narration-missing-ar-JO.txt`

in the versioned save directory, together with its channel. The set prevents duplicate log lines during one process.

## Build integration

- `Makefile.obj` adds `narration-arabic.o`.
- `Makefile` installs `dat/narration/ar-JO.json` into the data directory.
- Existing binaries are included in the bundle but are not authoritative final builds.

## Source-generation architecture

```text
C++ source + Crawl database text
            |
            v
extract-narration-inventory.py
            |
            v
ar-JO-source-inventory.json (candidate workload, source locations, expressions)

Hand-authored *.align + *.terms
            |
            +--> compile --check (structural validation)
            +--> alignment audit (human-review queue)
            v
compile-arabic-narration.py
            |
            v
ar-JO.json (generated runtime artifact)
```

The inventory is deliberately broader than final narration scope. It preserves prompts, dynamic expressions, and other candidates so exclusion is contextual and explicit rather than accidental.
