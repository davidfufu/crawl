# Testing, Build, and Runbook

The current repair gate passed source-wide compiler validation, 5/5 tests, and a full make. Re-run these commands after any catalog/runtime change; see [REPAIR_GATE_2026-08-10.md](REPAIR_GATE_2026-08-10.md).

## Prerequisites

- Canonical working directory: `/Users/davidfu/Documents/Projects/crawl/crawl-ref/source`
- Python 3 for catalog tools.
- Crawl build dependencies already used by the repository.
- A terminal/font capable of displaying the Arabic presentation glyphs used by the renderer.
- For local Tiles, DejaVu Sans Mono is the documented fallback message font.

## 1. Validate editable sources

```sh
cd /Users/davidfu/Documents/Projects/crawl/crawl-ref/source
python3 util/compile-arabic-narration.py --check
```

Expected snapshot result:

```text
Valid Arabic narration sources: 2236 entries
```

Also run:

```sh
git diff --check
```

## 2. Audit a file

```sh
python3 util/audit-arabic-narration-alignment.py --file database_magic.align
python3 util/audit-arabic-narration-alignment.py --file database_magic.align --neutral --coarse
```

`--file` accepts a basename or normalized path. Unknown files now fail instead of returning a misleading empty result. Use `--id-from` and `--id-to` for a bounded range.

Audit output is a review queue. A nonzero count may represent a valid idiom. A zero count does not prove fine alignment.

## 3. Report conservative coverage

```sh
python3 util/report-arabic-narration-coverage.py --by-file
```

Interpret with caution: template coverage is not credited as exact text, and raw candidates include out-of-scope messages.

## 4. Refresh source inventory

Only after deciding to synchronize with current Crawl source:

```sh
python3 util/extract-narration-inventory.py
```

This overwrites `dat/narration/ar-JO-source-inventory.json`. Review source changes before replacing the snapshot inventory.

## 5. Generate canonical runtime JSON

The canonical JSON is current. After QA or for explicit current-catalog testing:

```sh
python3 util/compile-arabic-narration.py
```

Expected output would currently be approximately:

```text
Wrote 2236 entries to .../dat/narration/ar-JO.json
```

Do not confuse generation with release approval. Existing-entry repair QA is complete, but full-game coverage, native-speaker sign-off, Tiles rebuilding, and live playthrough testing remain incomplete.

## 6. Configure the game

Add to the Crawl `init.txt` used for the test process:

```text
arabic_narration = true
arabic_narration_file = narration/ar-JO.json
arabic_narration_log_missing = true
```

For local Tiles if the selected font does not contain the required glyphs:

```text
tile_font_msg_file = DejaVuSansMono.ttf
```

The catalog loads once per process. Restart Crawl after changing the file or option.

## 7. Build console

From `crawl-ref/source`:

```sh
make -j4 crawl
cp crawl crawl-arabic-console
```

Use the repository's normal platform-specific flags if the local build environment requires them. Do not overwrite the user's unrelated pre-existing `crawl-console` artifact.

Repair-gate result: `make -j2 crawl` passed, and `./crawl -version` reported Crawl `0.35-a0-840-g1b83f8deab`.

## 8. Build local Tiles

```sh
make -j4 TILES=y crawl
cp crawl crawl-arabic-tiles
```

Because console and Tiles use different build configuration, rebuild each deliberately rather than assuming one binary covers both.

## 9. Run

From `crawl-ref/source`:

```sh
./crawl-arabic-console
```

or:

```sh
./crawl-arabic-tiles
```

If using a dedicated test rc file, pass it with the Crawl command-line option supported by this checkout (commonly `-rc <path>`). Confirm the active data directory contains the freshly generated `dat/narration/ar-JO.json`.

## 10. Minimum smoke-test matrix

### Exact message

Trigger a known exact entry such as a staircase or common player event. Verify all three lines, exact English, and consistent colors.

### Pattern capture

Trigger numeric gold or another bounded regex entry. Verify the number appears correctly in all rows and does not reverse incorrectly in Arabic.

### Database template

Trigger a miscast, god speech, or monspell entry with bracket/token substitutions. Verify every Arabic/romanization capture uses the glossary and no English term leaks through.

### Missing entry

Trigger an eligible uncovered line. Verify:

- the Arabic missing marker appears;
- the romanized marker appears;
- original English remains visible;
- the line is appended once to `narration-missing-ar-JO.txt`;
- repeated identical messages are not repeatedly logged in one process.

Also test a missing or invalid **catalog file**. In that case Arabic rendering must decline the message and Crawl must preserve its normal original-English output; it must not show the per-entry untranslated marker.

### Excluded UI

Exercise prompts, inventory/equipment, floor items, examination, diagnostics/errors, stats, and map interaction. Verify they remain normal and are not converted into three-line messages.

### RTL and shaping

Test:

- Arabic letters with right-only joining;
- tashkeel positioning/association;
- lam/alif sequences;
- mixed digits;
- Latin proper names/placeholders;
- punctuation;
- multiple colored segments in reordered Arabic.

### Message behavior

Verify a three-line narration unit does not join to an adjacent Crawl message and does not break `--more--` behavior or message history.

## 11. Visual QA

For every front end, inspect:

- legibility of foreground palette on phrase backgrounds;
- neutral `w=0` visibility;
- color consistency for reordered Arabic;
- separator background behavior at group boundaries;
- line wrapping for long Arabic, romanization, and English;
- narrow terminals and resized Tiles message panes;
- whether presentation-form glyphs exist in the selected font.

## 12. Automated test gaps

No dedicated C++ unit-test suite for this feature is included. Recommended additions:

- source parser tests for escapes and whitespace;
- compiler tests for exact/pattern/template reconstruction;
- terms tests including empty conjugation mapping;
- closure/contiguity failure fixtures;
- coarse-alignment audit fixtures;
- Arabic shaping tests for each supported letter form;
- mixed-direction tests;
- channel eligibility tests;
- exact/pattern/missing runtime lookup tests;
- snapshot tests for the three-row formatted output.

## 13. Bundle verification

From the bundle root:

```sh
shasum -a 256 -c reports/SHA256SUMS.txt
```

The checksum list was created before itself was added, so it verifies the other bundled files. Paths are absolute in the snapshot report; if the bundle moves, normalize the prefixes or run from the original location.
