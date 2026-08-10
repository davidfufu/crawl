# Translation and QA Workflow

## 1. Stabilize the source tree

Before assigning work, ensure no two workers own the same `.align` or `.terms` file. Concurrent edits to one file produced transient closure and duplicate-pattern failures during this project. One writer per file is the safe rule.

Run:

```sh
cd /Users/davidfu/Documents/Projects/crawl/crawl-ref/source
python3 util/compile-arabic-narration.py --check
```

Record any pre-existing errors so a worker does not misattribute another file's concurrent failure.

## 2. Refresh the inventory when Crawl source changes

```sh
python3 util/extract-narration-inventory.py
```

The generated `dat/narration/ar-JO-source-inventory.json` records C++ message calls and supported database alternatives with source paths, lines or keys, expression kind, and text/template. It is a candidate inventory, not an automatic translation list.

The current snapshot inventory contains:

- 3,718 C++ message-call records;
- 1,849 exact C++ strings;
- 1,551 formatted C++ strings;
- 106 constructed C++ expressions;
- 212 fully dynamic C++ calls;
- 6,257 database alternatives;
- 2,339 exact database alternatives;
- 3,918 database templates.

## 3. Determine eligibility from context

For each candidate, inspect its source context. Classify it as:

- eligible complete narration;
- eligible bounded dynamic template;
- already covered exact string/runtime pattern;
- fragment assembled into a larger runtime message;
- UI/prompt/map/stat/inventory/examination content;
- diagnostic/debug/wizard/error content;
- unsafe unbounded dynamic content;
- name-generation/reference/alias/control data.

Do not translate isolated fragments as if they are complete runtime lines. Do not omit an eligible dynamic family merely because it is difficult; record why it is deferred and what term/runtime support it needs.

## 4. Claim a disjoint source scope

A translation assignment should specify:

- source files or database keys;
- destination `.align` and `.terms` files;
- exact starting frontier or generated gap list;
- exclusions;
- established glossary and proper-name conventions;
- required validation commands;
- expected handoff information.

Do not use naive “continue after the last catalog entry” logic for non-monotonic catalogs. `database_magic.align` demonstrated that source-order records can already appear earlier in the file. Compare final exact lookup strings and `(KEY, PATTERN)` runtime keys against the compiled catalog.

## 5. Translate in context

For each eligible line:

1. preserve English exactly;
2. understand speaker, target, gender, number, action, tone, and game lore;
3. write natural Jordanian Arabic with full phonetic tashkeel;
4. write learner romanization matching the Arabic;
5. reuse established recurring terminology;
6. transliterate unique proper names consistently;
7. preserve every runtime placeholder;
8. add reviewed terms for every bounded dynamic value;
9. skip and document unsafe captures rather than leak English.

## 6. Align at two levels

First choose useful semantic groups. Then assign fine word IDs inside each group. The fine pass is not optional. For each segment ask:

- What exact lexical material does this word express?
- Is the relationship reversed in order but still separable?
- Is the Arabic word fused with a pronoun or possessive?
- Is an Arabic function word added by grammar?
- Is a multiword idiom genuinely indivisible?
- Would giving two words the same color teach a false correspondence?

## 7. Validate continuously

Structural check:

```sh
python3 util/compile-arabic-narration.py --check
```

Broad mapping review:

```sh
python3 util/audit-arabic-narration-alignment.py --file FILE.align
```

Neutral mapping review:

```sh
python3 util/audit-arabic-narration-alignment.py --file FILE.align --neutral
```

Whitespace check:

```sh
git diff --check
```

Run checks at checkpoints, but do not let checkpoint validation substitute for manual review.

## 8. Independent QA

The reviewer should not rely on the translator's summary. Review the actual EN/AR/LA rows entry by entry. Confirm:

- natural Jordanian meaning;
- full and plausible tashkeel;
- romanization accuracy;
- exact English reconstruction;
- correct template captures;
- proper name consistency;
- fine lexical IDs;
- honest retained fusions/idioms;
- neutral grammar only;
- absence of English fallback in Arabic/romanization.

Record exact reviewed ranges. A worker returning after a partial range must not be described as completing the full file.

## 9. Generate runtime data

Only after source validation:

```sh
python3 util/compile-arabic-narration.py
```

This replaces canonical `dat/narration/ar-JO.json`. The canonical JSON is current; regenerate it after source changes before full-catalog playtesting.

## 10. Build and test both front ends

Build console and local Tiles separately. Preserve the generated catalog in the expected data path. Test:

- three-row order;
- readable Arabic joining and RTL order;
- mixed Arabic/numbers/Latin placeholders;
- synchronized word colors;
- phrase backgrounds;
- exact/pattern/template matches;
- missing fallback and missing log;
- no translation of prompts, map, stats, inventory, equipment, examination, diagnostics, or errors;
- no message joining across the three-line unit.

## 11. Use the missing log

Play with:

```text
arabic_narration = true
arabic_narration_log_missing = true
arabic_narration_file = narration/ar-JO.json
```

Review `narration-missing-ar-JO.txt`, trace every line back to context, and add it to the source inventory/translation queue only if it is in scope.

## 12. Handoff discipline

Every batch handoff must state:

- files changed;
- exact entry count added or reviewed;
- exact start/end IDs or key list;
- source exclusions and reasons;
- glossary changes;
- compiler result;
- broad/neutral audit result;
- unresolved ambiguities;
- whether the work is coverage-complete, structurally complete, alignment-reviewed, or merely a checkpoint.
