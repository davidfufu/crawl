# Work History

## 2026-08-10 — repair gate completion

Historical material below is preserved. The canonical state is now 2,236 entries (one duplicate removed), 205 terms, completed authored-entry bulk QA, repaired missing-catalog fallback, 5/5 tests, full make success, and 148 documented extractor-limit orphans. See [REPAIR_GATE_2026-08-10.md](REPAIR_GATE_2026-08-10.md).

This is an ordered narrative of the work. Exact wall-clock timestamps were not recorded for every event; the project unfolded during the 2026-08-10 session, with reference material prepared on 2026-08-09.

## 1. Reference discovery

The work began by examining `/Users/davidfu/Documents/ArabicReadingHelper` to understand a pipeline that produces synchronized Arabic, pronunciation/romanization, and English layers. Relevant ideas included structured parallel text, content/presentation separation, learner-facing output, generation workflows, and reader styling.

The Crawl project at `/Users/davidfu/Documents/Projects/crawl` was then inspected. The user narrowed the target:

- support console and local Tiles;
- translate narration, not map or stats;
- show Arabic, romanization, and English;
- use Jordanian Levantine Arabic with full tashkeel;
- ultimately cover the full game.

## 2. Missing-marker misunderstanding

An early runtime example displayed:

```text
مَا فِي تَرْجَمَة لِهَالسَّطْر لِسَّا.
mā fī tarjame la-hal-saṭr lissa.
Found a stone staircase leading down.
```

The user correctly noticed that the Arabic did not match the English. The Arabic was a missing-translation marker, not the staircase translation. This established the need to distinguish missing status text from actual aligned translation and strengthened the request for full coverage.

## 3. OpenNefia alignment model adopted

The user supplied `/Users/davidfu/dev/OpenNefia/Support/ArabicAlignment/Arabic_Dialogue_Align.txt` and its renderer/spec/annotation documentation. The project adopted its strongest concepts:

- hand-authored alignment as source of truth;
- broad semantic group plus fine word correspondence;
- neutral grammar;
- non-positional mapping;
- reordered and discontinuous correspondence;
- strict renderer/editor contracts.

Crawl-specific adaptations were designed for Jordanian Arabic, different romanization, C++ runtime integration, database templates, and console/Tiles rendering.

## 4. Runtime architecture implemented

The following were added or modified:

- narration options and documentation;
- central interception in `message.cc`;
- `narration-arabic.cc/.h` renderer;
- exact and regex/template catalog lookup;
- terms expansion;
- three-row rendering;
- foreground word colors and phrase backgrounds;
- Arabic presentation-form shaping and cell-order RTL handling;
- missing-message placeholder and log;
- Makefile object/data installation.

Initial console and local Tiles binaries were built. Console capture through a curses terminal was difficult to verify automatically, so final visual testing remained weak.

## 5. Editable compiler and tooling built

The project moved from early runtime JSON units to editable `.align` source files. Tools were added for:

- compiling and structurally validating sources;
- migrating early units;
- extracting C++ and database source inventory;
- conservative coverage reporting;
- broad and neutral alignment auditing.

The authoritative translation guide documented dialect, romanization, marker semantics, structural invariants, dynamic templates, glossary terms, and human review requirements.

## 6. Early catalog construction

`core.align` established common exact and numeric examples such as stairs and gold. Parallel workers were then assigned disjoint domains:

- combat and magic;
- divine/monster/god content;
- exploration/player content.

Substantial catalogs were authored and repeatedly compiled source-wide. The workers refined noun/adjective inversions, possessive fusions, complementizers, idioms, discontinuous negation, and grammatical neutrals.

## 7. Coverage expansion

Catalog families grew to include:

- `combat_magic.align` — combat, summoning, translocation, transformation;
- `exploration_player.align` — exploration and player progression;
- `divine_monsters.align` — abilities, monsters, religion, wrath;
- `general_player.align` — broad player action/status feedback;
- `database_magic.align` — all eligible miscasts and part of monspell;
- `database_godspeak.align` — Xom and post-Xom god speech;
- small database files for decor, insults, monflee, monspeak, shouts, and weapon noises;
- runtime gap files for safe static C++ narration.

Counts passed milestones around 723, 1,205, 1,519, 1,800, 1,986, and finally 2,236 authored entries. These were structural counts, not proof of complete translation or QA.

## 8. Model and worker changes

Early subagents stopped after usage limits. At the user's request, replacement workers were explicitly launched on GPT-5.6 Terra. Work was divided by file to avoid conflicts. The user repeatedly asked to keep three worker slots full.

The environment did not provide a persistent unattended queue: agents ended after a turn, bounded batch, source exhaustion, or model limit. The coordinating agent manually refilled slots. Some source files contained only a handful of eligible messages, so workers legitimately completed quickly; other workers prematurely handed off partial ranges.

## 9. Larger task-load experiment

The user requested 10× and then 20× worker assignments. Workers were instructed to process roughly 100 and then 200 entries before handoff. This increased throughput but exposed a serious quality regression: some bulk entries used blanket `1.1` phrase alignment. They structurally compiled but failed the intended per-word learning experience.

The apparent speed of a 100-entry Godspeak batch triggered user skepticism. A direct sample confirmed that the count was real but the fine alignment was not acceptable. Coverage expansion was stopped and the work shifted to correction.

## 10. QA recovery

Three QA streams were established:

- a 100-entry Godspeak bulk range;
- the full database magic file, prioritizing monspell bulk work;
- all 106 `runtime_gap.align` entries.

Important findings:

- automated structural compilation did not detect coarse semantic alignment;
- the broad-audit script could miss blanket phrase alignment or be invoked with an incorrect path-valued filter that selected no file;
- agent summaries sometimes said “zero candidates” when an independent correct command showed many;
- exact range accounting was required because “completed” often meant only a turn ended.

The Godspeak `dbgods_amen`–`dbgods_zot_mist` range was eventually reviewed 100/100. Database magic broad candidates fell from 120/115-era counts to 89. Runtime gap repair reached entries 48–56 except one known hole.

## 11. Connectivity interruption

The user's internet connection was disrupted. All three active QA workers reported stream-disconnect errors. A source-wide compile after the interruption confirmed files on disk were intact. Workers were restarted from exact ranges.

## 12. Usage-limit interruption

The Godspeak reviewer began examining the preceding 100-entry block `dbgods_needs_atmosphere`–`dbgods_chortles`, found 110 broad candidates, and then hit the GPT-5.6 Terra usage limit. That block is explicitly unfinished in this snapshot.

## 13. Documentation snapshot

The user requested meticulous project documentation, a complete work history, all relevant files in one folder, and inclusion of incomplete work. Active writes had stopped. The bundle was created as a non-destructive copy with:

- canonical Crawl implementation and data;
- all incomplete catalogs and terms;
- current and stale runtime artifacts;
- existing binaries;
- source inventory and original database text;
- OpenNefia reference materials;
- relevant ArabicReadingHelper code/docs;
- git status/patch, coverage, audits, and checksums;
- this documentation suite.

## 14. User-mandated repair-only gate

The user stopped all new coverage and required every bulk-processing mistake and any other discovered defect to be repaired first. Three long-running QA streams and the coordinating agent then revisited Godspeak, database magic, runtime gap, and general player data while the compiler/audit tooling was hardened.

The repair gate produced these material results:

- the audit CLI gained path normalization, unknown-file failure, empty-file handling, bounded ID ranges, a coarse mode, and five regression tests;
- all current `runtime_gap.align` entries were manually revisited, including the earlier named hole and later ranges;
- both 100-entry Godspeak bulk blocks, the preceding Godspeak range, and the post-Xom material were manually reviewed;
- all database-magic warnings were classified through multiple passes, with confirmed coarse mappings repaired;
- all 324 `general_player.align` triples and all current strict warnings were reviewed;
- small runtime/database files and all active glossary files received follow-up checks;
- one duplicate contamination record was removed, reducing the source-wide catalog from 2,237 to 2,236 unique entries;
- exact English order, punctuation, Arabic meaning, Jordanian register, tashkeel, Latinization, and word-color IDs were corrected across the catalog;
- 148 conservative catalog-orphan reports were independently checked and attributed to finite variants/helper paths/templates or extractor limitations;
- a missing/invalid-catalog runtime fallback bug was fixed so normal English remains visible;
- the canonical JSON was regenerated to 2,236 entries and 205 terms;
- the audit tests passed 5/5, the full console build passed, and the console version smoke test passed.

No new narration coverage was added during this phase. The current audit warnings were retained only after manual review found genuine idioms, analytic constructions, fused morphology, construct-state inversions, or support grammar. Overall game coverage, native-speaker sign-off, Tiles rebuilding, and full live playtesting remain open.

## 15. Linguistic-only recheck after the repair gate

The user clarified that the remaining concern was not compilation, warning counts, or new translation coverage, but mistranslations that might still survive from upstream bulk processing. All coverage and build work stopped again.

Three independent linguistic streams and the coordinator reread every existing entry in the four highest-risk catalogs: 449 Godspeak, 407 database-magic, 324 general-player, and 105 runtime-gap records, for 1,285 total. The Godspeak and Magic term material was also reread. No entry was added.

This stricter pass changed 78 existing records and 9 Magic glossary rows. It found real residual defects that earlier structural/audit-oriented review had not established as corrected: missing negatives, wrong word senses, accidental MSA, a dart translated as a full arrow, entropy translated as chaos, “test subjects” translated as “test topics,” abstract help substituted for helpers, spell/general-magic confusion, Dungeon/prison-cell confusion, duplicated possessive placeholders, malformed Jordanian grammar, and Arabic/Latinization/word-ID errors.

After applying and rereading those edits, no confirmed known bulk-created translation defect remained in the four target catalogs. One stylistic rather than semantic uncertainty remains for the elliptical `dbgods_more_of_you` sentence. Full details and exact entry IDs are in `LINGUISTIC_RECHECK_2026-08-10.md`.

## Lessons recorded

1. Structural validity is necessary but not sufficient.
2. Translation count must be separated from review count.
3. One writer per source file prevents shared-tree conflicts.
4. Generated gap lists are safer than source-tail continuation in non-monotonic catalogs.
5. Exact range IDs are better than vague “batch complete” summaries.
6. Larger task size must not relax fine correspondence requirements.
7. Network/model interruptions are recoverable when source files are continuously validated and saved.
8. A full-game translation needs a persistent ownership/status ledger beyond raw inventory extraction.
