# Linguistic-Only Bulk Repair Recheck — 2026-08-10

Completed: **2026-08-10 23:45 +04**.

## Purpose and boundary

This recheck was ordered after the earlier repair gate because successful compilation and audit output did not answer the user's main concern: whether mistranslations introduced by high-speed bulk processing were still present.

The recheck therefore ignored coverage expansion, builds, generated artifacts, and unrelated implementation work. It added no narration entries. Its only acceptance criteria were:

- the Arabic preserves the exact English meaning and game context;
- the Arabic is natural Jordanian Levantine rather than accidental Modern Standard Arabic;
- full tashkeel is internally coherent;
- Latinization represents the Arabic actually written;
- semantic word IDs give honest synchronized coloring across English, Arabic, and Latinization;
- template placeholders do not duplicate Arabic pronouns, possessives, subjects, or objects.

## Manual coverage

Four catalogs identified as the highest-risk bulk-authored sources were reread entry by entry:

| Catalog | Existing entries reread | Entries left unread |
|---|---:|---:|
| `database_godspeak.align` | 449 | 0 |
| `database_magic.align` | 407 | 0 |
| `general_player.align` | 324 | 0 |
| `runtime_gap.align` | 105 | 0 |
| **Total** | **1,285** | **0** |

The 34 Godspeak term rows and all 57 lines in `database_magic.terms` were also reread. This pass changed **78 existing entry records** and **9 Magic glossary rows**. It added **0** new entries.

## Confirmed Godspeak repairs

Eighteen unique Godspeak records changed:

- `dbgods_item_pack_jump`, `dbgods_one_item_pack_jump`, and `dbgods_items_pack_jump`: replaced formal `فَوْرًا` with Jordanian `عَالطُّولْ`, with matching Latinization.
- `dbgods_item_billows`: repaired gender agreement and Latinization for the unfelt wind.
- `dbgods_torments_living`: removed a stray closing quote and restored the final hamza in `الأَحْيَاءْ`.
- `dbgods_more_of_you`: repaired unbound-plural grammar and standardized Dungeon terminology.
- `dbgods_pulls_back_quietude`, `dbgods_walls_truth`, and `dbgods_recalls_dungeon_civilisations`: replaced `الزِّنْزانة` (“prison cell”) with the project term `الدَّهْلِيزْ` (“Dungeon”).
- `dbgods_oh_no_you_dont`: replaced the semantically weak “not like this” with the intended “you are not going to do it.”
- `dbgods_thinks_hilarious` and `dbgods_pak_welcome4`: replaced accidental MSA `جِدًّا` with Jordanian `كْتِيرْ`.
- `dbgods_ever_be`: repaired future/continuative grammar.
- `dbgods_ely_penance`: replaced the noun “diligence” in an invalid predicate with natural Jordanian adjective grammar.
- `dbgods_pak_welcome2`: corrected “test subjects,” which had been mistranslated as “test topics.”
- `dbgods_pak_welcome7`: repaired word-ID correspondence in “No one tells a god not to play god.”
- `dbgods_pak_death2`: corrected “good help” from abstract “assistance” to actual helpers/assistants and repaired the clause grammar.
- `dbgods_yred_penance`: repaired shifted semantic IDs across death, holy martyrdom, means, and nothing.

All 34 Godspeak terms were reread; no confident term-row correction was required.

## Confirmed database-magic repairs

Thirty-five unique Magic records changed:

`dbmagic_air_sparks_shower_monster`, `dbmagic_alchemy_body_turns_material`, `dbmagic_alchemy_mouth_colour`, `dbmagic_earth_mini_sandstorm`, `dbmagic_fire_flame_thin_air`, `dbmagic_hexes_body_glows_monster`, `dbmagic_hexes_light_dims_monster`, `dbmagic_hexes_light_dims_player`, `dbmagic_hexes_patch_dims`, `dbmagic_hexes_sleepy_monster`, `dbmagic_monspell_glows_magenta`, `dbmagic_necromancy_black_tinge_monster`, `dbmagic_necromancy_dims_monster`, `dbmagic_necromancy_world_dims`, `dbmagic_translocation_distorted_monster`, `dbmagic_translocation_floor_ceiling_switch`, `dbmagic_translocation_rift_opens`, `dbmagic_translocation_world_distorted`, `monspell_bloodprince_spreads`, `monspell_call_lost_souls`, `monspell_dissolution_gurgles_absent_god`, `monspell_eruption`, `monspell_fravashi_champion`, `monspell_gastronok_aversion_salt`, `monspell_gastronok_casts`, `monspell_gastronok_casts_target`, `monspell_gastronok_eyestalks_mumble`, `monspell_grasping_roots_runs`, `monspell_guardian_serpent_coils`, `monspell_guardian_serpent_gestures_tail`, `monspell_guardian_serpent_weaves_patterns`, `monspell_jeremiah_slurred_invocation`, `monspell_slug_dart`, `monspell_water_torrent`, and `monspell_wiglaf_blood_mountain`.

Material corrections included:

- “bright magenta” changed from “light-colored magenta” (`فَاتِحْ`) to vivid/bright `فَاقِعْ`;
- twelve formal-MSA “momentarily” renderings and one formal temporary-rift rendering changed to Jordanian timing expressions;
- a dart was distinguished from a full-sized arrow;
- “call/beckon forth” souls and a champion changed to the correct summoning verb;
- an absent-god phrase was put in natural Arabic order;
- a nonsensical adjective meaning “indicated” in the eyestalk line was replaced with “protruding”;
- a false vocative particle was removed from “blood o the mountain”;
- Gastronok's spell-casting lines were made natural Jordanian;
- the salt-aversion sentence was repaired for dialect and semantic scope;
- the water torrent now rises *through* the monster;
- guardian-serpent upper-body, tail, and tongue templates no longer duplicate possessive marking;
- Jeremiah's slurred invocation now represents an actual slurred incantation;
- Arabic spelling and Latinization errors such as `byishuqqu` and a missing Arabic `ي` were repaired.

Nine `database_magic.terms` rows changed: `Ashes`, `flames`, `uncomfortably`, `extremely`, `golden`, `silvery`, `metallic`, `leaden`, and `crystalline`. The changes repaired Jordanian register, template agreement, and Arabic–Latinization correspondence.

## Confirmed general-player and runtime-gap repairs

All 324 `general_player.align` entries were reread. No additional confirmed error remained after the preceding exhaustive repair pass, so this recheck made no new change to that file.

Twenty-five `runtime_gap.align` records changed:

`runtime_gap_draw_magical_energy`, `runtime_gap_god_no_gold`, `runtime_gap_god_no_gold_fund`, `runtime_gap_god_cant_leap_sea`, `runtime_gap_god_cant_stand_monster`, `runtime_gap_god_cant_pass_sea`, `runtime_gap_deck_entropy`, `runtime_gap_deck_regenerate`, `runtime_gap_quiver_nearly_hit_self`, `runtime_gap_book_already_know_spell`, `runtime_gap_book_mind_full`, `runtime_gap_book_inexperienced`, `runtime_gap_book_not_found`, `runtime_gap_book_no_spells`, `runtime_gap_book_servitor_no_spells`, `runtime_gap_god_too_terrified_leap`, `runtime_gap_god_blocked_leap`, `runtime_gap_god_blocked_pass`, `runtime_gap_nothing_answered_call`, `runtime_gap_ice_covers_body`, `runtime_gap_quiver_injured_reckless`, `runtime_gap_quiver_confused_aim`, `runtime_gap_quiver_confused_attack`, `runtime_gap_quiver_no_hostiles`, and `runtime_gap_misc_stasis_prevents_teleport`.

These changes restored omitted negations, corrected entropy that had been rendered as chaos, distinguished an individual spell and plural spells from general magic/sorcery, repaired casting terminology, fixed Jordanian clause connectors, corrected grammar/tashkeel, and synchronized Arabic pronunciation with Latinization. The two source English records containing `line pass` remain exact to Crawl's source; their Arabic conveys the intended “pass” action rather than reproducing the apparent source artifact.

## Current conclusion and remaining nuance

No confirmed lingering bulk-created mistranslation, broken Arabic–Latinization correspondence, or dishonest semantic word-ID mapping remains in these four high-risk catalogs after this entry-by-entry recheck.

This is a statement about **known defects in the existing authored entries**, not a claim that game-wide coverage is complete or that a model review can replace native-speaker release sign-off. One non-blocking stylistic nuance is recorded: `dbgods_more_of_you` is intentionally elliptical and poetic in English. Its present Arabic is coherent and meaning-preserving, but a native Jordanian editor could reasonably prefer another poetic formulation.

The canonical editable files under `/Users/davidfu/Documents/Projects/crawl/crawl-ref/source/dat/narration/ar-JO-src/` contain these repairs. The bundle's earlier `snapshot/` copies predate this 23:45 linguistic recheck unless explicitly refreshed; this document records that distinction to prevent stale snapshot data from being mistaken for the canonical source.
