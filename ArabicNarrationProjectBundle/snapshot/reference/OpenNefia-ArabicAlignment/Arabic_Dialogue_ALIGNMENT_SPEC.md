# Tri-Column Alignment Spec

Lets a client paint EN / AR / LA in matching colors at **two levels**:

| Level | Field | Renders as |
|---|---|---|
| Phrase | `g` | a shared colored **underline** spanning the phrase in all three columns |
| Word | `w` | the **text color** of an individual word inside that phrase |

A phrase is the unit of meaning that survives translation; a word is an
individual token matched across columns where a clean 1:1 correspondence
exists. `qabl kam daqeeqa` is one phrase (one underline) but three words
(three tints), matched to `a few` / `minutes` / `ago`.

```
EN: {7.1|a few} {7.2|minutes} {7.3|ago.}
AR: {7.3|قبل} {7.1|كم} {7.2|دقيقة}
LA: {7.3|qabl} {7.1|kam} {7.2|daqeeqa}
     └────────── one underline, g=7 ──────────┘
       three distinct text colors, w=1,2,3
```

Where the languages do not divide the same way, the phrase still binds but
the words do not split. That is the honest outcome, not a gap to paper over.

## Files

| File | Role |
|---|---|
| `Arabic_Dialogue_Review.txt` | The corrected dialogue. Source of truth for **text**. |
| `Arabic_Dialogue_Align.txt` | Hand-authored alignment markup. Source of truth for **grouping**. |
| `Arabic_Dialogue_Align.json` | Generated from the above. What the client consumes. |
| `build_alignment.py` | Generator + validator. Regenerate the JSON after any edit. |

Never hand-edit the JSON. Edit `Arabic_Dialogue_Align.txt` and re-run the script.

## Markup

```
#12
EN: {1|You don't seem} {2|that} {3|hungry.}
AR: {1|شكلك مش} {3|جوعان} {2|هالقد}
LA: {1|shaklak mish} {3|joo'aan} {2|hal-qadd}
---
```

- `{g.k|text}` is one segment. `g` is the **phrase id**; `k` is the **word index within that phrase**.
- `.k` may be omitted. `{4|foo}` means `{4.1|foo}` — the phrase is a single word unit. Most segments are written this way.
- `k = 0` means **this word has no counterpart** in the other columns. It renders in the neutral text color but is still covered by the phrase underline. Use it for Arabic aspect markers (`عم`), resumptive pronouns (`ياها`), and English function words Arabic lacks.
- The builder converts each distinct `(g, k)` into an entry-local sequential **`w`**, numbered in English reading order, so a client cycles a palette on `w` exactly as it does on `g`.
- `n` in older text refers to `g`.
- Group ids are **local to the entry**. Entry 12's group 3 has nothing to do with entry 40's group 3. The client assigns a color per group id per entry, cycling whatever palette it wants.
- Ids are assigned in **English reading order** starting at 1, so palette cycling produces a stable left-to-right progression in the EN column.
- **Group order differs between columns.** That's the point. Entry 12 above is `1 2 3` in English and `1 3 2` in Arabic.
- Delimiters are curly braces, not square brackets, because the dialogue contains literal key names `[x] [z] [c] [f] [9] [0] [5] [*] [masaafe]`. Braces occur nowhere in the corpus.
- **Whitespace between segments is literal.** `} {` emits a space; `}{` emits nothing. Stripping the markup reproduces the original line byte for byte, and the build script asserts it. This matters for stutters and ellipses where the source has no space:

```
EN: {1|You...}{2|you} {3|scum!}          -> "You...you scum!"
AR: {1|إنت...} {2|إنت} {3|واطي!}          -> "إنت... إنت واطي!"
```

  The two columns legitimately differ here: the English has no space after the ellipsis, the Arabic does. Each column round-trips against its own original. Any gap other than `""` or `" "` is a build error.

## Group id 0: unaligned

`{0|...}` means **this text has no counterpart in the other columns**. Render it neutral (grey, or undecorated). It is not a color group.

Two cases:

**English orphans.** Arabic has no copula and no dummy auxiliaries.
```
EN: {1|What} {0|is} {2|your problem?}
AR: {1|شو} {2|مشكلتك؟}
LA: {1|shu} {2|mushkiltak?}
```

**Arabic orphans.** Arabic requires a relative pronoun where English drops it.
```
EN: {1|What} {2|skills} {3|can you} {4|teach me?}
AR: {1|شو} {2|المهارات} {0|اللي} {3|بتقدر} {4|تعلّمني ياها؟}
LA: {1|shu} {2|al-mahaaraat} {0|illi} {3|btiqdar} {4|t'allimni yaaha?}
```

`0` may appear any number of times in any column, including several times in one line.

## Discontinuous groups

A non-zero id may also appear **more than once in the same column**. This is required, not a mistake. Arabic fuses a possessive onto its noun where English splits them with an adjective:

```
EN: {1|Look at} {2|our} {3|fine} {2|selection.}
AR: {1|شوف} {2|تشكيلتنا} {3|الحلوة}
LA: {1|shoof} {2|tashkeeletna} {3|al-hilwe}
```

`تشكيلتنا` is one word meaning "our selection", so English "our" and "selection" both carry id 2 and the client paints both fragments the same color. Same pattern for English verb frames that Arabic expresses in one word:

```
EN: {2|a prince} {3|who had} {4|his shape} {3|changed}
AR: {2|أمير} {3|حوّلت} {4|شكله}
```

Clients must therefore treat `g` as a **set membership tag, not a position**. Do not assume one segment per id.

## Invariants (enforced by `build_alignment.py`)

1. **Text fidelity.** Stripping markup from each column reproduces the corresponding line in `Arabic_Dialogue_Review.txt` exactly. (The ` [RESTORED]` tag is stripped from EN before comparison.)
2. **AR/LA are structurally identical.** The LA column is a transliteration of the AR column, so it must have the *same number of segments, in the same order, with the same group ids*. Any divergence is a bug, not a translation choice.
3. **Group closure.** Every non-zero group id present in EN also appears in AR and LA, and vice versa. No orphaned colors.
4. **No gaps.** Non-zero ids in an entry form a contiguous run `1..N`.
5. **Entry count.** 277 entries, matching the review sheet order and index.

The script exits non-zero and prints the offending entry if any invariant fails.

## Segmentation rules used

- **One orthographic Arabic word = at most one segment.** Clitics stay attached: `بمحلك` ("in your shop") is one segment carrying one id. No coloring inside a printed word.
- **Split as fine as a clean correspondence allows.** Group only when the languages force it. `فريقك` is one word covering two English words, so `{2|your party}` ↔ `{2|فريقك}`.
- **Punctuation rides with its segment.** Sentence-final `.` `!` `?` `؟` attach to the last segment of the sentence. This means a group's punctuation can differ between columns (the Arabic column often drops a final period); that is expected and does not break invariant 1, since each column is checked against its own original.
- **Multi-sentence entries share one id space.** A 40-word tutorial line may run to group 30. Clients should cycle a palette rather than assume a small fixed set.

## JSON shape

```json
{
  "version": 1,
  "entryCount": 277,
  "entries": [
    {
      "i": 12,
      "restored": false,
      "en": [ {"g":1,"t":"You don't seem","sp":false}, {"g":2,"t":"that","sp":true}, {"g":3,"t":"hungry.","sp":true} ],
      "ar": [ {"g":1,"t":"شكلك مش","sp":false}, {"g":3,"t":"جوعان","sp":true}, {"g":2,"t":"هالقد","sp":true} ],
      "la": [ {"g":1,"t":"shaklak mish","sp":false}, {"g":3,"t":"joo'aan","sp":true}, {"g":2,"t":"hal-qadd","sp":true} ],
      "groups": [1,2,3]
    }
  ]
}
```

- `i` is the 1-based entry index, matching review-sheet order.
- `restored` mirrors the `[RESTORED]` tag: the English for this entry was reconstructed and is not yet verified against the game's string table.
- `groups` lists the non-zero ids in the entry, so the client can size its palette without scanning.
- `sp` means "a space precedes this segment". Rebuild a column with
  `segs.map(s => (s.sp ? " " : "") + s.t).join("")`. Do **not** join with a
  space unconditionally; four entries depend on `sp:false` mid-line.

## Client rendering notes

- The AR column is RTL. Segment order in the array is **logical order** (first segment is the rightmost on screen). Do not reverse the array; let the bidi algorithm place it.
- Color by `g`. Render `g == 0` neutral.
- Hover/tap on any segment should highlight the same `g` in the other two columns. That is the whole purpose of this file.
