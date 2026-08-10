# Risks and Known Issues

The 2026-08-10 repair gate closed known authored-entry bulk QA defects. A subsequent linguistic-only reread of all 1,285 entries in the four highest-risk bulk catalogs repaired another 78 records and 9 glossary rows; no confirmed known bulk-created linguistic defect remains in those catalogs. Remaining audit candidates are intentional warnings, not automatically open bugs. See [the repair gate](REPAIR_GATE_2026-08-10.md) and [the linguistic recheck](LINGUISTIC_RECHECK_2026-08-10.md). Overall coverage and native-speaker review remain release risks.

## Critical

### Canonical runtime JSON is current

The canonical `ar-JO.json` and editable sources both contain 2,236 entries. The
bundle artifact `artifacts/ar-JO-current-2236.json` matches that generated
catalog. Regenerate after future source edits; do not edit JSON by hand.

### Fine-alignment review is a continuing release safeguard

The repair gate completed the known authored-entry bulk QA. Remaining broad or
neutral audit hits are documented review warnings, not an open queue of known
defects. Native-speaker review remains necessary before release.

### Coverage is incomplete

The user requested the full game. Current catalogs are substantial but do not cover every eligible exact or dynamic narration family.

## High

### Automated audit false confidence

The audit is a review aid, not a linguistic proof. It can flag legitimate idioms and cannot independently determine whether a natural phrase-level mapping is semantically honest. The repaired CLI now normalizes full-path `--file` values, errors on unknown files, supports bounded ID ranges, and has a stricter coarse mode, but manual entry review remains mandatory.

### Tiles binary is not current

The console executable was rebuilt after the runtime fallback repair and passed a version smoke test. The included Tiles executable predates the final repair gate and must be rebuilt and tested before release.

### Dynamic English leakage

If a template capture lacks a reviewed term mapping, English may appear in Arabic/romanization or the entry may be unsafe. Current policy is to defer those templates, leaving coverage gaps.

### Linguistic review depth

Much content was produced by language models and reviewed through agent passes. No definitive native Jordanian linguistic sign-off is recorded. Tashkeel, idiomaticity, lore terms, and romanization may contain errors despite mechanical validity.

## Medium

### Broad channel default

The renderer uses a denylist of obvious UI channels. Eligible-by-channel does not always mean narration-by-context. Playtesting may expose unwanted three-line transformations in nonexcluded channels.

### Bespoke shaping and bidi

The renderer supports relevant Arabic forms but is not a full Unicode shaping/bidi implementation. Edge cases with unsupported letters, punctuation, combining marks, mixed scripts, and wrapping may occur.

### Catalog reload behavior

The catalog is loaded once per process/configured path. Editors must restart the game, which can be mistaken for a failed edit.

### Terms fragmentation

Terms live in several batch-owned files and the global `terms.tsv` is empty. Recurring concepts can drift in Arabic spelling or romanization. Consolidation/check tooling is desirable.

### Non-monotonic source catalogs

Source order and catalog order differ. Appending “after the last entry” caused attempted duplicates. Coverage work must compare actual runtime keys.

### Shared-worktree concurrency

Parallel agents share files. Concurrent edits caused transient closure and duplicate-pattern failures. Maintain exclusive file ownership.

### Worker lifecycle

Subagents ended at turn boundaries, partial ranges, source exhaustion, network failure, and usage limits. A completed task status was not equivalent to full project completion.

## Low or operational

### Empty `environment_runtime.align`

The file contains comments but no entries. It records an exhausted/duplicate scope, but some tooling displays a blank count. Keep or remove intentionally later.

### Missing log growth

The missing-message set deduplicates only within one process. Across sessions, the log can accumulate duplicate English lines and needs queue normalization.

### Exact whitespace normalization

Runtime lookup collapses whitespace and strips tags. This is useful but may conflate messages that differ only in formatting. Exact English source reconstruction remains important.

### Regex performance and compatibility

Patterns are compiled into `std::regex` and tried in keyed buckets. Large future catalogs should be profiled. Compiler escaping must remain compatible with the C++ regex dialect.

### Color accessibility

The seven-color palette and dark phrase backgrounds have not been comprehensively tested for color-vision deficiency, terminal themes, or contrast in Tiles.

## Security and privacy

- The bundle includes source code, translations, references, and local absolute paths in reports/checksums.
- It excludes the large novel text from ArabicReadingHelper because it is not required for this Crawl handoff.
- No API keys or `.env` secrets were intentionally copied.
- Review the bundle before publishing outside the local environment.
