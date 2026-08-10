# Crawl Jordanian Arabic Narration Project Bundle

Initial snapshot: **2026-08-10 21:55 +04**; repair-gate refresh: **23:23 +04**; linguistic-only recheck: **23:45 +04**  
Canonical repository: `/Users/davidfu/Documents/Projects/crawl`  
Bundle path: `/Users/davidfu/Documents/Projects/crawl/ArabicNarrationProjectBundle`

This folder is a self-contained technical, linguistic, historical, and operational handoff for the unfinished Jordanian Arabic narration mode being added to Dungeon Crawl Stone Soup (DCSS/Crawl). It contains the implementation, editable language catalogs, incomplete work, generated inventories, reference projects, existing binaries, validation reports, and detailed documentation of what was attempted and what remains.

Nothing was moved out of the Crawl repository. Files under `snapshot/` are copies taken at the date above. The canonical working files remain under `crawl-ref/`. Make future edits in the canonical repository, not in this bundle, unless the bundle is deliberately being used as a recovery source.

## Mission in one paragraph

When the player enables Arabic narration, eligible gameplay narration should appear as three stacked lines: fully vocalized Jordanian Levantine Arabic, learner-facing romanization, and the original English. Corresponding semantic words receive synchronized foreground colors across all three lines. Broader phrase relationships receive a shared background channel so honest non-one-to-one Arabic/English mappings remain understandable. Map rendering, player statistics, prompts, inventory/equipment UI, examination UI, and diagnostics remain unchanged. Translation content is stored separately from game logic in editable, hand-reviewed source files.

## Snapshot headline

- **2,236 authored source entries pass structural compilation.** See [the current repair gate](docs/REPAIR_GATE_2026-08-10.md) for the completed bulk QA, runtime fallback repair, tests, and remaining scope boundary.
- The canonical generated `crawl-ref/source/dat/narration/ar-JO.json` is current and contains **2,236 entries**.
- `artifacts/ar-JO-current-2236.json` is a fresh generated artifact from the snapshot sources.
- Translation coverage is incomplete.
- The repair gate is complete for existing authored entries; retained audit warnings are documented honest idioms, fusions, analytic constructions, or support grammar.
- A later linguistic-only recheck manually reread all **1,285** entries in the four highest-risk bulk catalogs and repaired **78 existing records** plus **9 Magic glossary rows**, with no new coverage. See [Linguistic-Only Bulk Repair Recheck](docs/LINGUISTIC_RECHECK_2026-08-10.md).
- The console binary was rebuilt after the runtime fallback repair and passed a version smoke test. The Tiles binary remains older and must be rebuilt and retested before release.
- The worktree is uncommitted and dirty; the exact status and tracked patch are captured under `reports/`.

## Reading order

1. [Project Charter](docs/PROJECT_CHARTER.md) — mission, scope, non-goals, and success criteria.
2. [Current Status and Incomplete Work](docs/CURRENT_STATUS_AND_INCOMPLETE_WORK.md) — precise state at snapshot time.
3. [Architecture](docs/ARCHITECTURE.md) — runtime flow, renderer, catalog, shaping, and build integration.
4. [Data Format and Alignment Contract](docs/DATA_FORMAT_AND_ALIGNMENT.md) — the source-of-truth markup and linguistic rules.
5. [Translation and QA Workflow](docs/TRANSLATION_AND_QA_WORKFLOW.md) — how to extend the project safely.
6. [Work History](docs/WORK_HISTORY.md) — chronological record, including failed approaches and recoveries.
7. [Testing, Build, and Runbook](docs/TESTING_BUILD_AND_RUNBOOK.md) — validation, generation, building, and runtime testing.
8. [Decisions and Conventions](docs/DECISIONS_AND_CONVENTIONS.md) — dialect, names, romanization, channels, and design choices.
9. [Risks and Known Issues](docs/RISKS_AND_KNOWN_ISSUES.md) — technical and linguistic hazards.
10. [Handoff and Next Work](docs/HANDOFF_AND_NEXT_WORK.md) — ordered continuation plan.
11. [File Manifest](docs/FILE_MANIFEST.md) — what is included and why.
12. [Agent and Batch Ledger](docs/AGENT_AND_BATCH_LEDGER.md) — detailed source-family and QA handoffs.
13. [Linguistic-Only Bulk Repair Recheck](docs/LINGUISTIC_RECHECK_2026-08-10.md) — exact final reread scope, corrected IDs, defect classes, and residual nuance.

## Folder layout

```text
ArabicNarrationProjectBundle/
├── README.md
├── docs/                         Project documentation written for this handoff
├── reports/                      Checksums, validation, coverage, git state, patch
├── artifacts/
│   ├── ar-JO-current-2236.json   Fresh generated runtime catalog
│   └── binaries/                 Existing console and local Tiles executables
└── snapshot/
    ├── crawl-ref/                Relevant canonical Crawl files, preserving paths
    └── reference/
        ├── OpenNefia-ArabicAlignment/
        └── ArabicReadingHelper/
```

## Authority hierarchy

1. The editable `*.align` and `*.terms` files are the linguistic source of truth.
2. `docs/arabic_narration_translation_guide.md` is the annotation contract.
3. The compiler is the mechanical format authority.
4. The generated JSON is a runtime artifact, never the editing source.
5. Automated audits identify review candidates; they do not prove translation or alignment quality.
6. This bundle records the snapshot but does not supersede later canonical changes.

## Integrity and reproducibility

- `reports/SHA256SUMS.txt` records checksums for every bundled file present before the checksum file was generated.
- `reports/compiler_check.txt` records the source-wide structural compiler result.
- `reports/catalog_and_audit_counts.tsv` records per-file entry and audit counts.
- `reports/coverage_report.txt` records conservative source coverage.
- `reports/canonical_git_status.txt` and `reports/canonical_git_diff.patch` capture repository state.

## Immediate warning

Do **not** hand-edit the canonical generated `ar-JO.json`, assume every audit warning is an error, or assume a zero automated audit proves linguistic quality. The project discovered a bulk-processing regression where whole phrases were assigned one word ID; the repair gate manually reviewed the current authored catalog and retained phrase IDs only where finer colors would misrepresent the translation. Overall source coverage and native-speaker release review remain incomplete.
