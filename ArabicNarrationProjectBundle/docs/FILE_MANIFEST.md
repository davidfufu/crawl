# File Manifest

The machine-verifiable file-level inventory is `reports/SHA256SUMS.txt`. This document explains the logical contents and their authority.

## Bundle-native documentation

| File | Purpose |
|---|---|
| `README.md` | Landing page, status headline, reading order, authority rules. |
| `docs/PROJECT_CHARTER.md` | Mission, user intent, scope, non-goals, success criteria. |
| `docs/ARCHITECTURE.md` | Runtime and generation architecture. |
| `docs/DATA_FORMAT_AND_ALIGNMENT.md` | Markup, invariants, language and alignment contract. |
| `docs/TRANSLATION_AND_QA_WORKFLOW.md` | End-to-end inventory, translation, validation, review workflow. |
| `docs/CURRENT_STATUS_AND_INCOMPLETE_WORK.md` | Quantitative state and exact unfinished ranges. |
| `docs/WORK_HISTORY.md` | Chronological record including mistakes and interruptions. |
| `docs/TESTING_BUILD_AND_RUNBOOK.md` | Commands and test matrix. |
| `docs/DECISIONS_AND_CONVENTIONS.md` | Dialect, names, romanization, visual and scope decisions. |
| `docs/RISKS_AND_KNOWN_ISSUES.md` | Technical, linguistic, process, and release risks. |
| `docs/HANDOFF_AND_NEXT_WORK.md` | Ordered continuation plan. |
| `docs/FILE_MANIFEST.md` | This logical manifest. |
| `docs/SNAPSHOT_METADATA.md` | Snapshot facts and provenance. |
| `docs/AGENT_AND_BATCH_LEDGER.md` | Detailed domain assignments, batch counts, QA ranges, and worker incidents. |
| `docs/LINGUISTIC_RECHECK_2026-08-10.md` | Final linguistic-only reread scope, exact repaired IDs, defect classes, and residual nuance. |

## Reports

| File | Purpose |
|---|---|
| `reports/compiler_check.txt` | Source-wide compiler result at snapshot. |
| `reports/coverage_report.txt` | Conservative authored-vs-inventory coverage output. |
| `reports/catalog_and_audit_counts.tsv` | Per-catalog entries, broad, and broad+neutral counts. |
| `reports/canonical_git_status.txt` | Dirty worktree status. |
| `reports/canonical_git_diff.patch` | Patch for tracked Crawl modifications. Untracked files are copied separately. |
| `reports/SHA256SUMS.txt` | SHA-256 checksums for bundled files existing when generated. |
| `reports/BUNDLE_TREE.txt` | Sorted relative-path listing of the complete bundle. |
| `reports/DOCUMENTATION_VERIFICATION.md` | Final copied-snapshot and documentation verification record. |

## Runtime artifacts

| File | Status |
|---|---|
| `artifacts/ar-JO-current-2236.json` | Canonical generated runtime artifact from all 2,236 repaired source entries. |
| `artifacts/history/ar-JO-current-2237-pre-repair.json` | Historical pre-repair artifact retained for provenance. |
| `artifacts/binaries/crawl-arabic-console` | Current post-repair console build; full build and version smoke test passed. |
| `artifacts/binaries/crawl-arabic-tiles` | Earlier local Tiles build; rebuild required. |
| `artifacts/history/crawl-arabic-console-pre-repair` | Historical console binary preserved before the repaired build replaced the active artifact. |

## Crawl documentation snapshot

Under `snapshot/crawl-ref/docs/`:

- `arabic_narration.md` — end-user mode documentation;
- `arabic_narration_translation_guide.md` — authoritative editor contract;
- `options_guide.txt` — complete Crawl options guide with Arabic option additions.

## Crawl C++ and build snapshot

Under `snapshot/crawl-ref/source/`:

- `narration-arabic.cc` — catalog loader, matcher, shaping, color styling, missing logging, three-row renderer;
- `narration-arabic.h` — renderer public interface;
- `message.cc` — central message interception integration;
- `options.h` — option storage;
- `initfile.cc` — option registration/defaults;
- `Makefile.obj` — renderer object inclusion;
- `Makefile` — runtime catalog installation.

These are complete copies, not diffs. The tracked-only diff is also in `reports/`.

## Tooling snapshot

Under `snapshot/crawl-ref/source/util/`:

- `compile-arabic-narration.py` — parser, template compiler, validation, JSON generation;
- `validate-arabic-narration.py` — validation wrapper;
- `audit-arabic-narration-alignment.py` — broad/neutral human-review report;
- `extract-narration-inventory.py` — C++/database workload extraction;
- `report-arabic-narration-coverage.py` — conservative coverage report;
- `migrate-arabic-narration-units.py` — one-time early-source migration utility.

## Narration data snapshot

Under `snapshot/crawl-ref/source/dat/narration/`:

- `ar-JO-source-inventory.json` — 2.1 MB generated candidate inventory with source locations/expressions;
- `ar-JO.json` — current 2,236-entry canonical runtime artifact;
- `ar-JO-src/README.md` — editor landing page;
- all editable `.align` and `.terms` files, including incomplete and empty work.

Included alignment files:

- `combat_magic.align`
- `core.align`
- `database_decor.align`
- `database_godspeak.align`
- `database_insult.align`
- `database_magic.align`
- `database_monflee.align`
- `database_monspeak.align`
- `database_shout.align`
- `database_wpnnoise.align`
- `divine_monsters.align`
- `environment_runtime.align` (empty scope record)
- `exploration_player.align`
- `general_player.align`
- `monster_runtime.align`
- `runtime_gap.align`
- `spell_runtime.align`

Included terms files:

- `database_godspeak.terms`
- `database_insult.terms`
- `database_magic.terms`
- `database_monflee.terms`
- `divine.terms`
- `terms.tsv`

## Original Crawl database sources

Under `snapshot/crawl-ref/source/dat/database/`:

- `decorlines.txt`
- `godspeak.txt`
- `graffiti.txt`
- `insult.txt`
- `miscast.txt`
- `miscname.txt`
- `monflee.txt`
- `monspeak.txt`
- `monspell.txt`
- `shout.txt`
- `wpnnoise.txt`

These preserve translation context and allow database inventory/template reconciliation without searching the whole checkout.

## OpenNefia alignment reference

The complete directory `/Users/davidfu/dev/OpenNefia/Support/ArabicAlignment` was copied to `snapshot/reference/OpenNefia-ArabicAlignment/`, including:

- `Arabic_Dialogue_Align.txt` — 93 KB hand-authored source of truth;
- `Arabic_Dialogue_Review.txt`;
- `Arabic_Alignment_RENDERER_GUIDE.md`;
- `Arabic_Dialogue_ALIGNMENT_SPEC.md`;
- `Arabic_Alignment_ANNOTATION_RULES.md`;
- `README.md`;
- `build_alignment.py`;
- `.gitignore`.

## ArabicReadingHelper reference

Relevant code, documentation, templates, tests, and plans were copied to `snapshot/reference/ArabicReadingHelper/`:

- root README/plans/instructions and requirements;
- all `docs/` files;
- all `src/` Python modules;
- all `templates/` HTML/CSS;
- parser/processor tests and greeting fixture.

Excluded deliberately:

- `Reverend Insanity 1 Arabic.txt` — large book content, not required to understand or continue Crawl implementation;
- generated output/cache/virtual environment files if any;
- API secrets or `.env` files;
- input placeholder only.

## Files not bundled

- The entire upstream Crawl repository, because the bundle captures all modified integration files, relevant database sources, and a generated source inventory with C++ locations/expressions. The canonical checkout remains the build context.
- The user's unrelated pre-existing `crawl-ref/source/crawl-console` binary.
- Unrelated Crawl assets, maps, libraries, and generated build objects.
- Any secrets.

## Recovery guidance

To recover the feature into a compatible Crawl checkout:

1. restore copied integration files to their preserved relative paths;
2. restore `dat/narration/ar-JO-src` and utility scripts;
3. regenerate `ar-JO.json` after source changes;
4. apply or inspect the tracked diff as needed;
5. run live console tests and rebuild/test Tiles;
6. run validation and QA before release.
