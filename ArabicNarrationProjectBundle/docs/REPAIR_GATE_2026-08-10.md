# Repair Gate — 2026-08-10

This bundle reflects the repaired canonical state: **2,236** authored entries and **205** glossary terms. One duplicate source entry was removed during the repair gate (2,237 → 2,236); no narration coverage was added.

## Completed QA

- All authored `database_magic.align` entries received bulk-range and follow-up manual alignment review. Confirmed translation, romanization, and semantic-word-ID errors were corrected; repeated/discontinuous IDs remain only for genuine fusions, idioms, and analytic Arabic constructions.
- Broad and neutral audits are warnings, not correctness verdicts. Their remaining candidates deliberately include `thin air` / `out of nowhere`, lexicalized game terms, support grammar, possessive fusions, and analytic renderings. They must be reviewed before changing, never mechanically eliminated.
- Runtime fallback was repaired: a missing or invalid catalog now preserves normal Crawl output instead of replacing every eligible message with the three-line missing-entry marker.
- The full source-wide test suite passed **5/5**, the full make completed, and compiler validation passes.
- `report-arabic-narration-coverage.py --catalog-orphans` reports 148 catalog orphans. They are documented extractor limitations: templates/regexes, formatting substitutions, generated text, finite dynamic variants, or intentionally out-of-scope raw-inventory gaps—not malformed catalog English.

## Current boundary

Translation/alignment QA is complete for the existing authored entries covered by this repair gate. Overall game coverage is still incomplete: dynamic/unsafe templates remain excluded, not every gameplay message is catalogued, and native-speaker review remains a release requirement. Do not infer that a successful compiler or a reduced audit count proves linguistic completeness.

## Linguistic-only recheck at 23:45 +04

The user subsequently required a stricter answer focused exclusively on lingering mistranslations from upstream bulk processing, not compiler or audit results. A new entry-by-entry reread covered all 1,285 records in `database_godspeak.align`, `database_magic.align`, `general_player.align`, and `runtime_gap.align`, plus the Godspeak and Magic term material. No new coverage was added.

That reread repaired 78 existing entry records and 9 Magic glossary rows. Confirmed problems included omitted negations, wrong lexical meanings, accidental MSA, spell-versus-general-magic confusion, entropy rendered as chaos, Dungeon rendered as a prison cell, duplicated template possessives, malformed Jordanian clauses, Arabic spelling/tashkeel defects, Latinization mismatches, and shifted semantic color IDs.

No confirmed known bulk-created linguistic defect remains in those four high-risk catalogs. One non-blocking stylistic nuance remains in the deliberately elliptical `dbgods_more_of_you` line; its current translation is coherent, but a native Jordanian editor might prefer a different poetic formulation. Exact scope and changed IDs are recorded in [Linguistic-Only Bulk Repair Recheck](LINGUISTIC_RECHECK_2026-08-10.md).
