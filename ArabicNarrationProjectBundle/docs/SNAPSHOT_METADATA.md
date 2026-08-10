# Snapshot Metadata

Post-snapshot documentation note: a linguistic-only canonical-source recheck completed at **2026-08-10 23:45 +04**. It manually reread 1,285 entries in the four highest-risk bulk catalogs and repaired 78 records plus 9 glossary rows. The canonical source contains those changes; the earlier `snapshot/` catalog copies and original checksum report predate them. See `LINGUISTIC_RECHECK_2026-08-10.md`.

## Identity

- Initial bundle timestamp: `2026-08-10 21:55:33 +04:00`
- Repair-gate refresh: `2026-08-10 23:23 +04:00`
- Time zone: Asia/Dubai (`+04`)
- Canonical project root: `/Users/davidfu/Documents/Projects/crawl`
- Canonical Crawl root: `/Users/davidfu/Documents/Projects/crawl/crawl-ref`
- Bundle root: `/Users/davidfu/Documents/Projects/crawl/ArabicNarrationProjectBundle`
- ArabicReadingHelper reference: `/Users/davidfu/Documents/ArabicReadingHelper`
- OpenNefia reference: `/Users/davidfu/dev/OpenNefia/Support/ArabicAlignment`

## Refreshed bundle statistics

- Size after repair-gate refresh: approximately 56 MB.
- Files after refresh: 136, including the checksum manifest itself.
- Current rebuilt console artifact: approximately 14 MB; older local Tiles artifact: approximately 16 MB.
- Source inventory: approximately 2.1 MB.
- Editable narration sources: 17 `.align` files, including one zero-entry scope file.
- Authored source entries: 2,236.
- Fresh bundled runtime entries: 2,236.
- Canonical runtime entries: 2,236 (current with editable sources).

## Validation at repair-gate refresh

```text
Valid Arabic narration sources: 2236 entries
```

`git diff --check` passed.

The canonical JSON and `artifacts/ar-JO-current-2236.json` are byte-identical. Audit unit tests passed 5/5. A full console build and version smoke test passed; Tiles was not rebuilt.

## Worker state at snapshot

- Bulk QA and runtime fallback repairs subsequently completed through the
  repair gate; historical interrupted-worker details remain in
  `WORK_HISTORY.md` and `AGENT_AND_BATCH_LEDGER.md`.
- No worker was actively writing when files were copied.

## Snapshot mechanics

- Canonical files were copied, not moved.
- Relative Crawl paths were preserved under `snapshot/crawl-ref`.
- The OpenNefia ArabicAlignment directory was copied completely.
- A relevant subset of ArabicReadingHelper was copied, excluding book content and secrets.
- The current 2,236-entry runtime JSON was regenerated in the canonical tree and copied byte-for-byte to `artifacts/`.
- The pre-repair 2,237-entry generated artifact is preserved under `artifacts/history/` for provenance only.
- SHA-256 checksums were generated under `reports/`.

## Provenance caution

This bundle includes model-generated translations and edits from multiple parallel agents. Mechanical validation and recorded QA do not constitute a warranty of linguistic correctness. The work history and current status deliberately preserve uncertainties and incomplete review rather than normalizing them away.
