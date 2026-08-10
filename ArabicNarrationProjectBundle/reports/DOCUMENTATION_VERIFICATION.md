# Documentation Bundle Verification

Verification performed after documentation completion on 2026-08-10.

## Passed checks

- Compiled the copied `snapshot/crawl-ref/source/dat/narration/ar-JO-src` using the copied compiler.
- Result: `Valid Arabic narration sources: 2236 entries`.
- Loaded `artifacts/ar-JO-current-2236.json` as JSON.
- Confirmed 2,236 runtime entries and 205 runtime terms.
- Compared copied `ar-JO-src` recursively against canonical source: no differences.
- Compared copied `narration-arabic.cc/.h` against canonical source: no differences.
- Compared copied OpenNefia ArabicAlignment directory recursively against its source: no differences.
- Confirmed every documentation file linked from the bundle README exists.
- Regenerated `BUNDLE_TREE.txt`.
- Regenerated and verified SHA-256 checksums for every bundled file except the checksum file itself.
- Bundle size after preserving the historical console and current rebuilt console: approximately 56 MB.
- Documentation size: 1,988 lines across README and project-native docs.

## Intentional conditions

- `artifacts/ar-JO-current-2236.json` is the current canonical runtime artifact; the pre-repair 2,237-entry file is retained in `artifacts/history/`.
- The repair gate recorded duplicate removal, 205 terms, completed existing-entry QA, 5/5 tests, full make, the runtime fallback repair, and 148 extractor-limit orphans.
- Overall gameplay coverage, dynamic/unsafe exclusions, and native-speaker review remain incomplete.
- Incomplete and zero-entry source files are included.
- The active console artifact is the current post-repair build and matches the canonical `source/crawl` hash; the pre-repair console is preserved under `artifacts/history/`. The Tiles artifact remains older and is marked for rebuild.
- The bundle itself appears as an untracked directory in the captured canonical git status.
