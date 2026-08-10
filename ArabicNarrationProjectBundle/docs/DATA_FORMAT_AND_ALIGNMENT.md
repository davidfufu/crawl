# Data Format and Alignment Contract

The canonical full contract is copied at `snapshot/crawl-ref/docs/arabic_narration_translation_guide.md`. This document explains the system in handoff form and records the quality failure that automated validation alone did not prevent.

## Source of truth

Edit UTF-8 files under:

`crawl-ref/source/dat/narration/ar-JO-src/`

Do not hand-edit `ar-JO.json`. It is generated.

## Exact entry

```text
# found_stone_stairs_down
EN: {1.1|Found} {2.1|a stone staircase} {3.1|leading down.}
AR: {1.1|لَقِيتْ} {2.1|دَرَجْ} {2.0|مِنْ} {2.2|حَجَرْ} {3.1|بْنَزِّلْ لَتَحْتْ.}
LA: {1.1|laqēt} {2.1|daraj} {2.0|min} {2.2|ḥajar} {3.1|bnazzil la-taḥt.}
```

The plain concatenated English becomes the exact runtime lookup string.

## Regex entry

```text
# found_gold
PATTERN: ^Found ([0-9]+) gold pieces\.$
KEY: Found
EN: {1.1|Found} {2.1|{1}} {3.1|gold pieces.}
AR: {1.1|لَقِيتْ} {2.1|{1}} {3.1|قِطَعْ} {3.2|ذَهَبْ.}
LA: {1.1|laqēt} {2.1|{1}} {3.1|qiṭaʿ} {3.2|dhahab.}
```

`KEY` narrows lookup to a first-word bucket. Captures are `{1}`, `{2}`, and so on.

## Crawl database template

```text
# monster_prays
TEMPLATE: @The_monster@ prays.
EN: {1.1|@The_monster@} {1.2|prays.}
AR: {1.1|@The_monster@} {1.2|بْصَلِّي.}
LA: {1.1|@The_monster@} {1.2|bṣalli.}
```

The compiler recognizes database `@token@` and `[choice|choice]` syntax, creates captures, and replaces token occurrences in the aligned rows. Every predictable nonnumeric capture needs a reviewed terms mapping.

## Terms files

`*.terms` and `terms.tsv` use exactly three tab-separated columns:

```text
English runtime value<TAB>fully vocalized Arabic<TAB>romanization
```

Local batch terms are combined at compile time. Keys are normalized for whitespace and must be unique across all terms files. An English conjugation suffix such as `s` may intentionally map to empty Arabic and empty romanization.

## Marker semantics

Every segment marker is `{g.w|text}`.

- `g` is a broad semantic phrase group.
- `w` is a fine word-correspondence ID within that group.
- `{g|text}` abbreviates `{g.1|text}`.
- `w=0` is grammatical/support material within group `g` with no honest direct counterpart.
- `{0.0|text}` is fully unaligned material.

Equal nonzero `(g,w)` values across rows receive equal foreground colors. Equal `g` values share phrase background styling. IDs—not token positions—define correspondence.

## Required invariants

1. Entry IDs are globally unique.
2. Exact normalized English lookup text is unique.
3. Final runtime `(KEY, PATTERN)` pairs are unique.
4. English reconstructs exactly, including punctuation and meaningful whitespace.
5. Arabic and romanization have identical segment count, order, `(g,w)` IDs, and separators.
6. Every nonzero group exists in English and Arabic/romanization.
7. Every nonzero `(g,w)` exists in English and Arabic/romanization.
8. Positive group IDs are contiguous from 1.
9. Positive word IDs within a group are contiguous from 1.
10. Arabic source is NFC-normalized logical-order Unicode.
11. Arabic source contains no Presentation Forms.
12. Arabic words include basic tashkeel.
13. An Arabic segment contains at most one orthographic word or one placeholder.
14. Capture numbers do not exceed the regex capture count.

## Honest alignment rules

### Atomic Arabic orthography

Do not split attached conjunctions, articles, prepositions, object pronouns, or possessive suffixes merely to mimic English. An Arabic word may correspond to a multiword English phrase.

### Natural word order

Noun/adjective order, construct-state possession, and verb/subject ordering may differ. Reorder IDs on the Arabic row rather than forcing English syntax.

### One-to-many and many-to-one

Use repeated IDs or phrase-sized correspondences only when the relationship is genuinely indivisible. If individual lexical components are defensible, assign distinct `w` IDs.

### Neutral grammar

Use `w=0` only for support material such as a complementizer, resumptive pronoun, relative linker, aspect marker, vocative particle, or governed preposition that has no standalone English counterpart. Do not use neutral IDs as a shortcut for lexical content.

### Discontinuous mappings

An ID may recur in separated runs for a construction such as Arabic `مَا ... إِشِي` corresponding to English “nothing.”

## Romanization standard

- `ā ī ū` for long vowels;
- `ē ō` when the Jordanian pronunciation requires them;
- `ʿ` for ع;
- `ʾ` for hamza;
- `ḥ ṣ ḍ ṭ ẓ` for the relevant consonants;
- learner-facing pronunciation, not the OpenNefia `aa/ee/oo` convention;
- exact one-segment correspondence with Arabic.

## Full tashkeel standard

Tashkeel should reflect spoken Jordanian pronunciation, including dialectal consonant clusters. Do not add unpronounced MSA case endings. The compiler only checks that Arabic material has marks; it cannot judge whether the marks are correct or complete.

## The bulk-alignment regression

During high-volume parallel translation, some agents assigned the same `w=1` across whole clauses or sentences. This satisfied closure and contiguity, and in some cases escaped the broad-mapping audit. The result compiled but did not provide the requested per-word synchronized color learning aid.

Consequences:

- a structurally valid record is not necessarily well aligned;
- “audit count 0” is not sufficient evidence;
- a phrase may be divided into several `g` groups while every group still uses only `w=1`, hiding coarse internal alignment;
- manual bilingual inspection is mandatory.

## Automated audit limitations

The current audit reports a candidate when both are true for a `(g,w)` pair:

- English is broad (multiple segments or a segment containing spaces);
- Arabic contains multiple segments.

It optionally reports Arabic `w=0`. It does not prove correctness, does not detect every coarse one-English-to-one-Arabic phrase segment, and may report honest idioms. Future work should add a coarse-segmentation audit that compares lexical token counts and flags suspicious all-`w=1` groups without declaring them automatically wrong.

## Required human review record

For each reviewed batch, record:

- exact start/end entry IDs;
- number of entries reviewed;
- every retained broad case and its linguistic reason;
- every retained neutral segment and its reason;
- compiler result;
- broad and neutral audit counts;
- whether the review was independent of the translator.
