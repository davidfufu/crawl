# Current Status and Incomplete Work

Repair-gate refresh: **2026-08-10 23:23 +04**. Linguistic-only bulk recheck: **23:45 +04**.

## Executive status

The Jordanian Arabic narration architecture is implemented and the current editable catalog contains **2,236 unique authored entries** plus **205 glossary terms**. The canonical runtime file, `crawl-ref/source/dat/narration/ar-JO.json`, has been regenerated from those sources and contains the same 2,236 entries.

The emergency repair gate requested after bulk processing is complete for the existing authored catalog. All known bulk-created ranges were manually revisited; confirmed English reconstruction, Arabic meaning, tashkeel, romanization, glossary, duplicate, and semantic word-ID defects were corrected. Remaining audit warnings are documented Arabic fusions, analytic constructions, idioms, construct-state inversions, or support grammar—not an unreviewed defect queue.

A later linguistic-only recheck deliberately ignored build and audit success as evidence. It manually reread all **1,285** entries in the four highest-risk bulk catalogs (`database_godspeak`, `database_magic`, `general_player`, and `runtime_gap`) and the relevant Godspeak/Magic term material. It corrected **78 existing records** and **9 Magic glossary rows**, added no entries, and left no confirmed known bulk-created translation, Arabic–Latinization, or semantic-color defect in those catalogs. See `LINGUISTIC_RECHECK_2026-08-10.md` for exact IDs and changes.

The project is still not a complete translation of every game narration line. Dynamic or unsafe templates, context-dependent captures, and some eligible source families remain outside the authored catalog. A native Jordanian speaker has not performed final release sign-off, Tiles was not rebuilt in this gate, and live playthrough testing remains limited.

## Verified canonical state

- Authored entries: **2,236**.
- Glossary terms: **205**.
- Duplicate IDs/exact English/runtime patterns: **0** after compiler validation.
- Canonical JSON: **current**, 2,236 entries / 205 terms.
- Canonical JSON SHA-256: `51ecdfaa690a212af323b0becafd8273ba24afd1fd8ec52532697eed72aa9457`.
- Audit regression tests: **5/5 passed**.
- Full console build: `make -j2 crawl` **passed**.
- Console version smoke test: **passed**, Crawl `0.35-a0-840-g1b83f8deab`.
- Current console binary SHA-256: `f18d09da0157a31be72b6fa13250493e0472c1349e21d8d414788162467341e6`.
- `git diff --check`: **passed**.
- Catalog-orphan audit: **148** exact catalog records absent from the conservative raw inventory; all were reviewed and classified as finite variants, helper-generated strings, formatting substitutions, templates, or extractor limitations rather than malformed English.

## Catalog inventory and current audit-warning counts

The final column is the strict `--neutral --coarse` warning count. These are review prompts, not failed validation. Each bulk-era queue was manually classified before the repair gate closed.

| Source file | Entries | Broad | Strict | Current state |
|---|---:|---:|---:|---|
| `combat_magic.align` | 358 | 46 | 92 | Existing entries range-reviewed; retained warnings are documented phrase/fusion cases. |
| `core.align` | 40 | 7 | 14 | Core examples reviewed; warnings are analytic negatives/idioms. |
| `database_decor.align` | 20 | 1 | 3 | Repaired and revalidated. |
| `database_godspeak.align` | 449 | 41 | 73 | Both 100-entry bulk blocks and the preceding Godspeak range manually repaired/reviewed. |
| `database_insult.align` | 3 | 2 | 4 | Three bounded templates; glossary repaired and validated. |
| `database_magic.align` | 407 | 86 | 132 | All existing entries manually revisited; warnings classified as intentional analytic/idiomatic/fused mappings. |
| `database_monflee.align` | 5 | 0 | 0 | Fine alignment clean; broader dynamic source coverage remains deferred. |
| `database_monspeak.align` | 8 | 2 | 2 | Two distant-sound analytic constructions retained intentionally. |
| `database_shout.align` | 18 | 1 | 2 | Trumpeting lexicalization retained intentionally. |
| `database_wpnnoise.align` | 6 | 0 | 0 | Clean bounded sound entries. |
| `divine_monsters.align` | 265 | 15 | 28 | Full manual range review completed; warnings documented. |
| `environment_runtime.align` | 0 | 0 | 0 | Deliberately empty exhausted/duplicate scope artifact. |
| `exploration_player.align` | 218 | 44 | 94 | Full manual range review completed; warnings documented. |
| `general_player.align` | 324 | 176 | 302 | All 324 triples and all 302 warnings reviewed; 69 support-grammar, 57 coarse phrase-level, and 176 necessary many-to-one warnings retained. |
| `monster_runtime.align` | 5 | 0 | 0 | Fine alignment clean. |
| `runtime_gap.align` | 105 | 31 | 40 | All entries manually repaired/reviewed; 40 intentional Jordanian fusion/support warnings remain. |
| `spell_runtime.align` | 5 | 2 | 4 | Two analytic constructions plus strict duplicates retained intentionally. |

## Repair-gate results

### Duplicate and reconstruction repairs

One bulk-created runtime record reconstructed to the same exact English as an existing general-player record. `runtime_gap_player_contamination_faded` was removed rather than masking the duplicate, changing the catalog from 2,237 to **2,236** entries. Multiple English word-order and punctuation errors were also corrected, including spell-effect strings, Godspeak possessives and clauses, Makhleb punctuation, Ru/Yredelemnul/Zot lines, and general-player status narration.

### Translation and romanization repairs

Confirmed corrections included, among others:

- “incredibly bushy,” “into emptiness,” Arc Blade as an electric-arc artifact, waist-depth rain, blood rage, miasma, spell capacity/access, Abyss gateways that *lead* rather than move themselves, Zot’s power touching the player, and natural Jordanian intensifiers instead of MSA `جِدًّا`;
- malformed or redundant Godspeak Arabic, the wrong avuncular kinship adjective, and a Romanization character typo;
- insult-template noun duplication and `Submit` romanization (`ikhḍaʿ`);
- exact source order for icy armour, flame cloak, painful healing, heritage, contamination, unholy aura, darkness, and deity dialogue.

### Alignment repairs

Bulk blanket `w=1` mappings were replaced with lexical IDs wherever correspondence was defensible. Construct-state inversions, noun/adjective inversions, conjunctions, prepositions, phrasal verbs, repeated/discontinuous English units, possessive suffixes, and Arabic support grammar were reviewed explicitly. Phrase-level repetition remains only when splitting would falsely imply a one-to-one translation.

### Runtime fallback repair

`narration-arabic.cc` now returns to Crawl’s original English message if the configured Arabic catalog is missing or invalid. The three-line untranslated marker is used only after a valid catalog loads and an individual eligible narration message lacks coverage.

## Coverage that remains incomplete

This repair gate intentionally added no new narration entries. Remaining work is coverage expansion, not repair of the current catalog:

- unbounded monster, actor, item, spell, terrain, pronoun, weapon, and deity captures;
- source fragments assembled with runtime prefixes or caller-provided payloads;
- unsafe Godspeak `@staircase@` and trout-species records without reviewed term mappings;
- generic generated insult, weapon-noise, and monster-flee families beyond bounded mappings;
- exact/static messages requiring contextual review to distinguish narration from prompts, menus, diagnostics, map/status UI, and wizard/debug output;
- source families identified by the coverage report, including some religion, wrath, ability, item, delay, and spell-casting paths.

The conservative coverage report currently records 1,712 raw C++ candidates with 1,166 exact matches and 3,294 database candidates with 488 exact matches. Those ratios are not completion percentages because the inventories include out-of-scope UI/debug text and do not credit regex/template coverage.

## Release and testing status

| Area | State |
|---|---|
| Core renderer/integration | Implemented; integration review complete |
| Editable source format/compiler | Implemented and validated |
| Inventory/coverage/audit tools | Implemented; audit tests 5/5 |
| Canonical runtime JSON | Current: 2,236 entries / 205 terms |
| Existing-entry repair gate | Complete |
| Overall full-game coverage | Incomplete |
| Console build | Current full build and version smoke test passed |
| Tiles build | Older artifact only; rebuild pending |
| Live gameplay/playthrough QA | Limited; still required |
| Native Jordanian review | Not recorded; still required |
| Git commit/clean integration | Not done; worktree remains intentionally dirty/untracked |

## Historical interruptions

Earlier workers ended because of bounded turns, internet interruption, source exhaustion, and GPT-5.6 Terra usage limits. Those states are preserved in `WORK_HISTORY.md` and `AGENT_AND_BATCH_LEDGER.md` as history. They are not current unresolved repair items. See `REPAIR_GATE_2026-08-10.md` for the closure record and `HANDOFF_AND_NEXT_WORK.md` for the coverage-only next phase.
