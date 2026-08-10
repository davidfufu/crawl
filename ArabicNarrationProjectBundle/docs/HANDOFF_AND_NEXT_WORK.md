# Handoff and Next Work

Read [REPAIR_GATE_2026-08-10.md](REPAIR_GATE_2026-08-10.md) and [CURRENT_STATUS_AND_INCOMPLETE_WORK.md](CURRENT_STATUS_AND_INCOMPLETE_WORK.md) first. The repair-only gate is closed for the current 2,236 authored entries. Do not reopen reviewed phrase mappings merely because automated warnings remain.

## Priority 0: preserve the repaired checkpoint

- Continue in `/Users/davidfu/Documents/Projects/crawl/crawl-ref`, not inside this bundle.
- Keep `*.align` and `*.terms` as the linguistic source of truth; never hand-edit generated JSON.
- Before new coverage, rerun compiler validation, audit tests, JSON generation, and `git diff --check`.
- Maintain exclusive ownership per source file when using parallel agents.
- Consider a `codex/` feature branch and scoped commits after the user reviews the dirty worktree; no project commit exists yet.

## Priority 1: live end-to-end testing

The console binary now builds and its version command runs, but a real gameplay matrix is still required:

- exact lookup, numeric pattern, database template, and glossary substitutions;
- synchronized word colors across reordered Arabic, Latinization, and English;
- phrase backgrounds, neutral `w=0`, line wrapping, message history, and `--more--`;
- valid-catalog missing entry versus missing/invalid-catalog English fallback;
- missing-message logging and per-process deduplication;
- excluded prompts, inventory/equipment, stats, map, examination, diagnostics, and wizard/debug channels;
- Arabic shaping, tashkeel, mixed numbers/Latin captures, punctuation, and narrow windows.

Capture terminal evidence or screenshots for failures and record the exact emitted English used for lookup.

## Priority 2: rebuild and test Tiles

The console build is current. The bundled Tiles executable predates the final repair gate. Rebuild Tiles from current C++ source, test the configured Arabic-capable message font, and record the build command, platform, timestamp, and hash.

## Priority 3: native Jordanian review

All existing entries have agent/manual repair-gate review, but no native-speaker sign-off is recorded. Review:

- Jordanian naturalness versus accidental MSA;
- full learner-facing tashkeel on dialect forms;
- deity, monster, spell, and lore-name pronunciation;
- gender, number, possessive, and attached-pronoun choices;
- learner-friendly Latinization consistency;
- whether retained phrase-level mappings teach the intended correspondence honestly.

Record changes by entry ID and regenerate the catalog after each accepted batch.

## Priority 4: resume coverage from a generated gap ledger

Do not append from file tails. Compare runtime keys and source occurrences against the compiled catalog to avoid duplicates. Candidate families include:

- remaining safe religion, wrath, god-ability, item-action, delay, and spell-casting narration;
- bounded Godspeak, monspell, monflee, weapon-sound, and monster-speech templates with reviewed terms;
- eligible exact messages observed in `narration-missing-ar-JO.txt`;
- finite dynamic variants whose complete runtime English can be enumerated safely.

Exclude prompts, menus, stats, map/examination UI, diagnostics, wizard/debug output, and generated names unless the scope decision is explicitly revisited.

## Priority 5: build a source-occurrence ownership ledger

Create a generated inventory joined to a small annotation layer with:

- source file/line and emitted runtime string family;
- eligible, excluded, duplicate, deferred, or translated status;
- owner `.align` file and entry ID;
- exact, regex, or template key;
- translation/alignment/native-review status;
- exclusion or deferral reason.

This is the authoritative answer to “how many entries are left”; raw candidate counts alone are not.

## Priority 6: glossary consolidation

- Produce a normalized cross-file term report from all 205 active terms.
- Detect near-duplicate English keys, divergent Arabic spellings, and Latinization drift.
- Establish a project-wide convention for proper names and divine titles.
- Keep file-local mappings only where context changes the meaning.

## Priority 7: tooling improvements

The audit already supports path normalization, unknown-file failure, bounded ID ranges, neutral warnings, coarse warnings, and regression tests. Useful remaining improvements are:

- JSON/TSV machine-readable audit output;
- reviewed-exception annotations without hiding data;
- a generated-catalog freshness check for CI;
- compiler/audit fixtures for source-order regressions and dynamic terms;
- C++ tests for shaping, channel eligibility, exact/pattern/template lookup, and fallback behavior.

## Required commands after every accepted source batch

```sh
cd /Users/davidfu/Documents/Projects/crawl/crawl-ref/source
python3 util/compile-arabic-narration.py --check
python3 -m unittest util/test_arabic_narration_audit.py
python3 util/audit-arabic-narration-alignment.py --file FILE.align --neutral --coarse
python3 util/compile-arabic-narration.py
git diff --check
```

Then rebuild the relevant front end and perform a runtime smoke test.

## Status-report contract

Always report separately:

1. authored catalog entries;
2. structurally valid entries;
3. existing-entry translation/alignment review state;
4. native-speaker review state;
5. source-coverage state and exclusions;
6. current generated runtime entry count.

Never use “finished entries” as a synonym for full-game coverage.
