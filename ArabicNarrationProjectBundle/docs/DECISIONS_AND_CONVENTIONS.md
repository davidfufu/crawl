# Decisions and Conventions

## Language and learner design

- Use Jordanian Levantine Arabic.
- Default to masculine singular address.
- Use full phonetic tashkeel.
- Keep the original English as the third line for safety and comparison.
- Use a learner-oriented romanization with macrons and Arabic consonant symbols.
- Do not use OpenNefia's `aa/ee/oo` scheme.
- Store Arabic in logical order; the renderer performs shaping and visual ordering.

## Display design

- Row order is Arabic, romanization, English.
- Foreground color represents fine `(g,w)` word correspondence.
- Background color represents broad phrase group `g`.
- `w=0` is neutral grammar in a phrase.
- An underline was not used because Crawl does not expose a portable underline mechanism across console and local Tiles.
- The three-line block must not join to adjacent messages.

## Scope design

- Centralize interception in the shared message pipeline.
- Exclude clear UI and diagnostic channels.
- Do not touch map rendering or the stats panel.
- Preserve original English for missing and translated entries.
- Log missing eligible messages rather than silently losing coverage.

## Content design

- `.align` and `.terms` files are hand-editable source of truth.
- JSON is generated.
- Exact English is the default lookup key.
- Regex/pattern entries handle bounded runtime variables.
- Crawl database `TEMPLATE` syntax is compiled automatically.
- Dynamic terms require reviewed Arabic/romanization mappings.
- Fragments and unbounded actor/item/monster variables are deferred rather than guessed.

## Proper names and established spellings

The following project conventions were established in `divine.terms` and related sources:

| English | Arabic | Romanization |
|---|---|---|
| Xom | زُومْ | Zūm |
| Yredelemnul | يِرِدِلِمْنُولْ | Yiridilimnūl |
| Makhleb | مَخْلِبْ | Makhlab |
| Kikubaaqudgha | كِيكُوبَاكُودْغَا | Kīkūbākūdghā |
| Beogh | بِيُوغْ | Biyōgh |
| Zin | زِنْ | Zin |
| Jiyva | جِيفَا | Jīva |
| Fedhas | فِدْهَاسْ | Fidhās |
| the Shining One | الْمُنَوِّرْ | il-mnawwir |
| Zot | زُوتْ | Zūt |

These should be verified against actual current terms files before reuse because later translations sometimes varied romanization or vowel spelling. A project-wide glossary consolidation remains desirable.

## Missing placeholder decision

The Arabic sentence “مَا فِي تَرْجَمَة لِهَالسَّطْر لِسَّا.” intentionally means “There is no translation for this line yet.” It was initially mistaken for a translation of “Found a stone staircase leading down.” The incident established that missing placeholders must be visibly understood as status text, while the original English remains intact below.

## OpenNefia adaptation

Adopted:

- two alignment levels;
- hand-authored source markup;
- word IDs independent of array position;
- support for reordered and discontinuous correspondences;
- neutral grammatical segments;
- explicit annotation rules and renderer contract.

Adapted or changed:

- `g.w` notation instead of the exact OpenNefia representation;
- Jordanian Arabic target;
- different romanization;
- JSON compiler/runtime appropriate to Crawl;
- background phrase channel instead of underline;
- C++ console/Tiles shaping and message integration;
- dynamic Crawl template and terms support.

## ArabicReadingHelper influence

The earlier ArabicReadingHelper demonstrated the learning value of synchronized Arabic, pronunciation/romanization, and English layers, content processing separate from presentation, structured output, caching/generation concepts, and reader-oriented typography. Crawl's implementation differs by translating English game events into Arabic, using three rows rather than its planned four, embedding in a C++ game renderer, and requiring explicit per-word semantic alignment rather than only parallel text layers.

## Decisions still open

- Whether all invented gods should use one unified transliteration standard or selected descriptive titles should be translated.
- How to handle unknown runtime monster/item names without English fallback.
- Whether channel exclusion should become a narrower allowlist after playtesting.
- Whether a more complete Unicode bidi/shaping library can replace the bespoke renderer.
- Whether phrase backgrounds are visually subtle and readable enough in both front ends.
- Whether dialect and romanization should be reviewed by a native Jordanian speaker before release.
