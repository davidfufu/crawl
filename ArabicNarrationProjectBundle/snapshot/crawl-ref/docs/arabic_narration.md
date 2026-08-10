# Arabic narration mode

Arabic narration mode turns gameplay messages into a three-layer reading aid:

1. fully vocalized Jordanian Levantine Arabic;
2. learner-friendly romanization;
3. the original English.

Every word correspondence has the same foreground colour in all three rows.
A second, darker background channel links the broader semantic phrase, even
when an Arabic word represents several English words or a grammatical word has
no honest counterpart. The Arabic row reads right-to-left, so its groups may
appear in a different order from the two Latin rows.

The mode only intercepts the shared gameplay-message stream. It does not alter
the map, the player stat panel, prompts, inventory and equipment listings,
examination text, or diagnostics.

## Enable it

Add these settings to `init.txt`:

```
arabic_narration = true
arabic_narration_file = narration/ar-JO.json
arabic_narration_log_missing = true
```

The mode works in both console Crawl and local Tiles. The included DejaVu fonts
contain the Arabic presentation glyphs used by the renderer. If a local Tiles
font does not display Arabic, also set:

```
tile_font_msg_file = DejaVuSansMono.ttf
```

Restart Crawl after editing or switching the catalog; it is loaded once per
process.

## Edit the content

All editable language content lives in the `.align` files under
`source/dat/narration/ar-JO-src/`; the C++ code only loads, aligns, shapes,
colours, and displays the generated `ar-JO.json`. A source record looks like:

```
# start_resting
EN: {1.1|You start} {2.1|resting.}
AR: {1.1|بْتِبَلِّشْ} {2.1|تِرْتَاحْ.}
LA: {1.1|btiballish} {2.1|tirtāḥ.}
```

The number before the dot is a broad semantic group and controls the shared
background; the number after it is a word correspondence and controls the
shared foreground tint. `.1` may be omitted. `.0` is a neutral word inside
the phrase rather than a false correspondence. `{0.0|...}` is fully unaligned.
Correspondence is by IDs, never by array index, so natural Arabic word order
and discontinuous mappings are supported.

Never split an Arabic orthographic word to mimic English spacing. Use a
phrase-sized correspondence when a finer word mapping would be misleading,
and a neutral `.0` word for added grammar. The Arabic and latinization must
have identical segment IDs, order, and spacing. Romanization uses `ā`, `ī`,
and `ū` for long vowels, `ʿ` for ع, `ʾ` for ء, and dotted consonants where
useful. Arabic is phonetic Jordanian Levantine with full tashkeel.

Write Arabic as ordinary logical-order Unicode. Do not reverse the text and do
not enter Arabic Presentation Forms; the renderer performs shaping and visual
ordering for Crawl's cell-based console and Tiles message displays.

Read `docs/arabic_narration_translation_guide.md` for the complete annotation
contract. Compile and validate after editing:

```
python3 util/compile-arabic-narration.py
```

Use `--check` to validate without replacing the generated runtime JSON.

The complete source workload can be regenerated with:

```
python3 util/extract-narration-inventory.py
```

For a conservative progress report, run:

```
python3 util/report-arabic-narration-coverage.py --by-file
```

The report deliberately labels raw candidates separately: channel/context
review still excludes prompts, UI, diagnostics, and other non-narration text.

This inventory includes direct C++ messages as well as randomized monster,
god, miscast, weapon, dungeon-decoration, graffiti, and opening-narration text.

## Translation coverage

Crawl constructs many messages dynamically, so the catalog starts with common
exact messages and grows from observed play. When an eligible message has no
entry, the game keeps the required three-row layout, shows a clear “not yet
translated” marker, retains the original English, and writes the message once
to `narration-missing-ar-JO.txt` in the save directory.

Use that file as the translation queue: add reviewed records to an appropriate
`.align` source file, compile the catalog, and restart Crawl. This makes
missing coverage visible without hiding game information or coupling
translation work to C++ logic.
