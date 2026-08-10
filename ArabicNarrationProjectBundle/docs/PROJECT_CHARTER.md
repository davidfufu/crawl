# Project Charter

## Project name

DCSS Jordanian Arabic Three-Line Narration Mode.

## Mission

Turn the advancing gameplay narration of Dungeon Crawl Stone Soup into an integrated Arabic reading aid without altering the core map or gameplay UI. Each eligible narration event must remain fully intelligible to an English-speaking player while teaching natural Jordanian Levantine Arabic pronunciation and vocabulary.

The display unit is:

1. fully vocalized Jordanian Levantine Arabic;
2. learner-facing Latin romanization;
3. the exact original English message.

The three rows must share synchronized semantic coloring. The system must support honest non-one-to-one mappings rather than pretending every Arabic and English token corresponds by position.

## Original user intent consolidated

- Support both the console game and local Tiles.
- Translate the narration lines that appear as the player progresses through the game.
- Translate all eligible narration, ultimately covering the full game.
- Use Jordanian Levantine Arabic, not Modern Standard Arabic.
- Use full tashkeel reflecting spoken Jordanian pronunciation.
- Keep the English line visible.
- Add romanization for pronunciation.
- Synchronize per-word colors across Arabic, romanization, and English.
- Handle cases where one Arabic word represents several English words or vice versa.
- Keep translation content separate from game logic and easy to edit.
- Do not translate or disturb the player statistics panel.
- Do not alter map rendering.
- Preserve natural Arabic order and orthography.
- Use the OpenNefia Arabic alignment source as a strong reference, while adapting rather than copying it wholesale.

## Product principles

### Learning value

The Arabic and romanization must teach the same pronunciation. Word colors must convey real lexical relationships, not merely decorate corresponding positions.

### Gameplay safety

The original English is always visible. Missing translations must never hide gameplay information. Untranslated eligible messages use a visible placeholder and log the English text for later work.

### Linguistic honesty

Arabic morphology, construct state, attached pronouns, omitted copulas, reordered modifiers, and idioms frequently prevent one-to-one alignment. The format must represent those facts explicitly.

### Content/logic separation

C++ owns interception, loading, matching, shaping, coloring, and rendering. Human-editable `.align` and `.terms` files own English/Arabic/romanization content and correspondence IDs.

### Narrow UI scope

This is a narration mode, not a full game localization. The mode should not translate menus, map cells, stats, prompts, inventory listings, equipment listings, examination panels, diagnostics, errors, or developer output.

## In-scope content

- movement and exploration events;
- discoveries, stairs, portals, gold, environmental effects;
- combat narration and combat consequences;
- monster actions and speech;
- god speech, wrath, penance, gifts, and divine effects;
- spells, miscasts, transformations, summons, and status effects;
- player progression and action feedback;
- dungeon prose, fountain/decor lines, graffiti, audible shouts, and comparable database narration;
- exact messages and safely bounded dynamic templates;
- missing-message logging to drive later coverage.

## Out-of-scope content

- map glyphs, tiles, and map layout;
- HP/MP/AC/EV/stat panels and other persistent player-stat UI;
- prompts and target-selection instructions;
- inventory, equipment, quiver, shop, and floor-item listings as UI;
- examination/descriptive database screens;
- save/load, startup, macro, dump, diagnostic, wizard, debug, and error messages;
- generated item, gizmo, book, monster, and random proper-name fragments unless they are needed as bounded substitutions in narration;
- arbitrary dynamic actor/item/monster captures that cannot be translated without a reviewed runtime term mapping;
- full localization of menus or game commands.

## Linguistic target

- Dialect: Jordanian Levantine Arabic.
- Default addressee: masculine singular second person unless runtime context supplies otherwise.
- Vocalization: full phonetic tashkeel, without artificial MSA case endings.
- Register: natural spoken Jordanian suitable for a learner.
- Romanization: macrons for long vowels and Arabic consonant symbols as specified in the translation guide.
- Proper names: transliterate invented unique names consistently; translate descriptive titles when established by project convention.

## Definition of success

The project is release-ready only when:

1. the renderer works in both console and local Tiles;
2. enabled eligible narration always renders exactly three stable rows;
3. Arabic shaping and visual RTL order are readable;
4. English remains exact and visible;
5. source catalogs compile with no structural errors;
6. every catalog entry has bilingual review and fine alignment review;
7. every retained broad or neutral mapping has a defensible linguistic reason;
8. known safe narration inventory is translated or explicitly excluded with context;
9. dynamic templates never leak untranslated English into Arabic/romanization rows;
10. the generated runtime JSON is current;
11. console and Tiles binaries are rebuilt from the final source and smoke-tested;
12. missing-message logging works and is documented;
13. all changes are committed or otherwise preserved with a clean handoff.

## Current completion status

The architecture, source format, repaired existing-entry catalog, canonical runtime JSON, and current console build now validate. The project is **not** release-ready because full-game coverage, native-speaker sign-off, Tiles rebuilding, and live end-to-end playtesting remain incomplete.
