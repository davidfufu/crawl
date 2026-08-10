# Arabic narration translation and alignment guide

This is the authoritative contract for every hand-authored Arabic narration
record in Crawl. Read it completely before translating or reviewing a batch.
The runtime JSON is generated; edit the `.align` files under
`source/dat/narration/ar-JO-src/` instead.

The design borrows the useful two-level alignment model from OpenNefia's
Arabic alignment project, but the dialect, romanization, file format, runtime
renderer, and Crawl-specific scope are defined here.

## Language target

- Write natural Jordanian Levantine Arabic, not Modern Standard Arabic.
- Address the player as masculine singular unless the English or game state
  explicitly supplies another gender or number.
- Add full phonetic tashkeel. This includes dialectal initial consonant
  clusters and endings as pronounced; do not add case endings that are not
  pronounced in Jordanian speech.
- Prefer stable terms throughout the game. Translate ordinary actions,
  monsters, items, statuses, and scenery. Transliterate unique proper names.
- Romanization is learner-facing and must reflect the Arabic pronunciation:
  `ā ī ū` for long vowels, `ʿ` for ع, `ʾ` for hamza, and
  `ḥ ṣ ḍ ṭ ẓ` for the corresponding emphatic or pharyngeal consonants.
  Use `ē` and `ō` when the Jordanian pronunciation has those long vowels.
- Do not copy OpenNefia's `aa/ee/oo` romanization convention into Crawl.

## The editable format

Each entry is a block in a UTF-8 `.align` file:

```
# found_stone_stairs_down
EN: {1.1|Found} {2.1|a stone staircase} {3.1|leading down.}
AR: {1.1|لَقِيتْ} {2.1|دَرَجْ} {2.0|مِنْ} {2.2|حَجَرْ} {3.1|بْنَزِّلْ لَتَحْتْ.}
LA: {1.1|laqēt} {2.1|daraj} {2.0|min} {2.2|ḥajar} {3.1|bnazzil la-taḥt.}
```

Exact entries use the English line itself as the lookup text. Regex entries
add `PATTERN` and `KEY` before the three aligned lines:

```
# found_gold
PATTERN: ^Found ([0-9]+) gold pieces\.$
KEY: Found
EN: {1.1|Found} {2.1|{1}} {3.1|gold pieces.}
AR: {1.1|لَقِيتْ} {2.1|{1}} {3.1|قِطَعْ} {3.2|ذَهَبْ.}
LA: {1.1|laqēt} {2.1|{1}} {3.1|qiṭaʿ} {3.2|dhahab.}
```

Crawl database messages use `TEMPLATE` instead of a hand-written regex. Keep
the database's `@substitution@` and `[choice|choice]` tokens literally in all
three aligned lines; they may move to natural Arabic positions. The compiler
turns each token into a capture and generates `PATTERN`/`KEY` automatically:

```
# monster_prays
TEMPLATE: @The_monster@ prays.
EN: {1.1|@The_monster@} {1.2|prays.}
AR: {1.1|@The_monster@} {1.2|بْصَلِّي.}
LA: {1.1|@The_monster@} {1.2|bṣalli.}
```

Every possible ordinary substitution needs a `terms.tsv` mapping so its
Arabic and romanization do not fall back to Latin English. Bracket choices are
also captures and therefore use the same glossary.

Database tokens ending in `_conj` are grammatical suffix captures and may be
empty. A `*.terms` row may map a non-empty English suffix such as `s` to empty
Arabic and empty romanization; this intentionally emits no false text.

Separate entries with a blank line. Comments begin with `//`. An entry ID
begins with `#` and must be stable and unique across all source files.
Whitespace between marked segments is literal and is preserved. Attach
punctuation to the word or phrase it belongs to. Use `\|`, `\{`, `\}`, and
`\\` for those literal characters inside segment text.

## Two alignment levels

Every marker is `{g.w|text}`:

- `g` is a semantic phrase group. The renderer gives the group a subtle
  shared background across all three rows.
- `w` is the finer word-correspondence ID. The renderer gives equal nonzero
  `(g,w)` IDs the same foreground tint across Arabic, romanization, and
  English.
- `{g|text}` is shorthand for `{g.1|text}`.
- `w=0` means a neutral word inside phrase group `g`: it retains the group's
  background but is not falsely paired with a word in another language.
- `g=0` is a completely unaligned orphan. It must also use `w=0`, and receives
  neither group background nor correspondence tint.

IDs, never array positions, determine correspondence. Arabic may freely use a
different word order from English. The Arabic and romanization lines must have
exactly the same segment count, order, and `(g,w)` sequence.

For every nonzero `g`, all three rows must contain the group. For every
nonzero `(g,w)`, English and Arabic/romanization must both contain that pair.
Group IDs must be contiguous from 1; the positive word IDs inside each group
must also be contiguous from 1. IDs may repeat and may be discontinuous on a
line when grammar requires it.

## Honest non-one-to-one alignment

Do not force a one-to-one correspondence that the languages do not have.

- An Arabic orthographic word is atomic. Never split attached articles,
  prepositions, conjunctions, object pronouns, or possessive suffixes just to
  imitate English spacing.
- If one Arabic word expresses several English words, give the whole English
  phrase the same `(g,w)` as the single Arabic word. This is common with fused
  possessives and pronominal objects.
- If several Arabic words jointly express one English word, keep them in one
  `g`; use different positive `w` IDs only when each has an honest finer
  counterpart. Otherwise use a phrase-sized correspondence or `w=0` for the
  added grammatical word.
- Use `w=0` for real function words with no counterpart: aspect markers,
  complementizers, relative or resumptive pronouns, or an English copula or
  article absent from Arabic.
- Noun/adjective or construct-state inversions are normal. Reorder IDs on the
  Arabic line; never reorder the Arabic into unnatural English syntax.
- Repeating an ID in separated runs is valid for discontinuous constructions.
- When only the phrase meaning is defensible, use one phrase-sized alignment.
  A broad honest match is better than attractive but incorrect word colors.

The phrase background is also important in difficult cases: it shows the
learner that all words participate in the same meaning even when one is
neutral or the fine correspondence is discontinuous.

## Segmentation and text rules

- Put at most one Arabic orthographic word in an AR segment. Punctuation may
  stay attached. A placeholder that expands to a single term also counts as
  one word.
- The corresponding LA segment represents exactly that AR segment.
- English segments may contain several words when they map to one Arabic word
  or indivisible phrase.
- Store Arabic in normal logical reading order. Never reverse it and never use
  Arabic Presentation Forms; Crawl shapes and visually orders it at runtime.
- Preserve capitalization, punctuation, contractions, placeholders, and
  meaningful whitespace in the original English exactly.
- Capture placeholders are `{1}`, `{2}`, and so on. Each must refer to an
  existing regex capture. A capture containing an ordinary game term needs a
  reviewed mapping in `ar-JO-src/terms.tsv` or a batch-owned `*.terms` file
  before it can appear as translated
  Arabic; numbers may pass through unchanged. The glossary has exactly three
  tab-separated columns: exact English capture, fully vocalized Arabic, and
  learner romanization. Proper names should also be mapped there when their
  runtime form is predictable.

## Scope and consistency

Translate narration that reports the advancing game: movement, exploration,
combat, monster and god speech, spell and item effects, status changes,
dungeon prose, and comparable messages. Do not translate the map, stat panel,
prompts, equipment/inventory listings, examination UI, diagnostics, or errors.

Before inventing a recurring term, search all existing `.align` files. Reuse
the established Arabic spelling and romanization. If a recurring term is
ambiguous in context, report it to the coordinating agent instead of silently
creating a second convention.

## Required checks

From `crawl-ref/source`, run:

```
python3 util/compile-arabic-narration.py --check
```

The compiler enforces unique IDs and exact lookup text, Arabic/latinization
structural identity, cross-row group and word closure, contiguous IDs,
placeholder bounds, Arabic normalization, basic tashkeel presence, Arabic
word atomicity, and absence of presentation forms. Mechanical validation does
not prove a translation is natural or semantically correct; every batch still
requires bilingual review.

Run `python3 util/audit-arabic-narration-alignment.py --file FILE.align` to
list broad many-to-many correspondences. They are review candidates rather
than automatic errors: retain one only after deciding that finer colors would
misrepresent an idiom or genuinely indivisible phrase.
Add `--neutral` to audit every Arabic `w=0`; this catches content words that
were incorrectly made neutral merely to satisfy closure.

Escalate rather than guess when a line depends on unidentified speaker gender,
a pun, a source-code placeholder with unclear runtime content, a lore-specific
proper noun, or a term whose translation would conflict with established
usage.
