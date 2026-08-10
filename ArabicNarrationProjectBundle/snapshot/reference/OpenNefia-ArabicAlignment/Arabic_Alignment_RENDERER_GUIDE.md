# Renderer Guide: two-level Arabic alignment

For the engineer implementing the dialogue visuals. This explains what the
mapping is, why it exists, and how to render it. It does not prescribe colors.

Companion docs: `Arabic_Dialogue_ALIGNMENT_SPEC.md` is the data format
contract. This file is the intent and the rendering rules.

---

## 1. Why this exists

The dialogue panel shows three stacked lines: Arabic, latinization, English.
The player is learning Arabic by reading them together.

The first version colored **whole phrases** one color each. That worked for
seeing *which chunk means which chunk*, but it failed the actual learning goal:
if `qabl kam daqeeqa` is one solid block of blue against a blue
`just a few minutes ago`, the reader never learns that `daqeeqa` is the word
for "minutes". The phrase is legible; the vocabulary is not.

Removing phrase grouping would be worse — it is genuinely useful to see that
those three Arabic words form the one English idea, especially when word order
differs, which in Arabic it constantly does.

So both levels are kept, on different visual channels:

| Level | Field | Channel | Answers |
|---|---|---|---|
| Phrase | `g` | shared colored **underline** | "which chunk maps to which chunk" |
| Word | `w` | **text color** | "which word means which word" |

Two channels, two questions, no conflict.

---

## 2. The worked example

```
EN:  a few      minutes    ago.
AR:  قبل        كم         دقيقة
LA:  qabl       kam        daqeeqa
```

Annotated (`{phrase.word|text}`):

```
EN: {7.1|a few} {7.2|minutes} {7.3|ago.}
AR: {7.3|قبل}   {7.1|كم}      {7.2|دقيقة}
LA: {7.3|qabl}  {7.1|kam}     {7.2|daqeeqa}
```

Rendered:

```
   ┌── all three columns share ONE underline color (g=7) ──┐

EN   a few      minutes     ago.
     ‾‾‾‾‾      ‾‾‾‾‾‾‾     ‾‾‾‾
     tint A     tint B      tint C

AR   قبل        كم          دقيقة
     ‾‾‾        ‾‾          ‾‾‾‾‾
     tint C     tint A      tint B
```

`kam` and `a few` share tint A. `daqeeqa` and `minutes` share tint B. `qabl`
and `ago` share tint C. All six are underlined in the same phrase color. Note
the Arabic word order is different and that is the point — the tints carry the
correspondence, the underline carries the grouping.

---

## 3. Data contract

Consume `Arabic_Dialogue_Align.json`. Per entry, three arrays (`en`, `ar`,
`la`) of segments:

```json
{"g": 7, "w": 12, "t": "daqeeqa", "sp": true}
```

| Field | Meaning |
|---|---|
| `g` | phrase id, entry-local. `0` = no phrase counterpart. |
| `w` | word id, entry-local. `0` = no word counterpart. |
| `t` | the text to draw |
| `sp` | a space precedes this segment |

Entry-level: `i` (1-based index), `restored` (bool), `groups` (the non-zero
`g` values), `words` (the non-zero `w` values). Use `groups`/`words` to size
your palettes without scanning.

Both id spaces are **local to the entry**. Entry 12's `g=3` has nothing to do
with entry 40's `g=3`. Cycle a palette per entry.

---

## 4. Rendering rules

**Text color** — by `w`. `w == 0` renders in the default/neutral text color.

**Underline** — by `g`. `g == 0` gets no underline.

**Underline spans.** Draw one underline run per *maximal contiguous run of
segments sharing the same `g`*, in the same color. Do not bridge across an
intervening different phrase. This case is real:

```
EN: {1|Look at} {2.1|our} {3.1|fine} {2.1|selection.}
AR: {1|شوف}     {2.1|تشكيلتنا}       {3.1|الحلوة}
```

`تشكيلتنا` is one Arabic word meaning "our selection", so English "our" and
"selection" both carry `g=2` — but "fine" sits between them and belongs to
`g=3`. Draw two separate `g=2` underline runs in the same color. Do not
underline "fine" as part of phrase 2.

**Single-word phrases.** When a phrase contains exactly one word id and one
segment, the underline is redundant with the tint. Suppressing it there is
reasonable and will cut a lot of visual noise — roughly 40% of phrases are
1 word to 1 word. Your call; the data supports either.

**Space handling.** Honour `sp`. Rebuild a line as
`segs.map(s => (s.sp ? " " : "") + s.t).join("")`. Do **not** join with a space
unconditionally — a handful of entries deliberately have no space mid-line
(`You...you scum!`), and an unconditional join also leaves a trailing space on
every line. This was a shipped bug; it is fixed, don't reintroduce it.

**RTL.** The `ar` array is in **logical order** — the first segment is the
rightmost on screen. Do not reverse it; let the bidi algorithm place it. The
underline must follow the visual run, so compute underline geometry after
shaping and layout, not from array index.

---

## 5. Things you can rely on, and one you can't

Guaranteed by `build_alignment.py`, which fails the build otherwise:

1. Stripping markup reproduces the review sheet text exactly.
2. **`ar` and `la` are structurally identical** — same segment count, same
   order, same `(g, w)` on each. The latinization is a transliteration of the
   Arabic, so any divergence is a data bug, not a translation choice. You may
   safely index `la[i]` from `ar[i]`. **This is the only cross-column indexing
   that is ever valid.**
3. Every non-zero `g` in `en` appears in `ar`/`la` and vice versa.
4. Same for `w`, within each phrase.
5. `g` is contiguous `1..N` per entry; `w` is contiguous `1..M` per entry.

What you **cannot** rely on: **`en[i]` is not the counterpart of `ar[i]`.**
Arabic carries segments English has no counterpart for (the complementizer
`إنو`), and English carries the copula "is", which Arabic drops. Match by `g`
and `w`, never by array position. A prior version of the renderer index-mapped
the columns and silently deleted 17 Arabic words from the screen — entry 253
displayed "power to resurrect" with its object missing. Don't.

Related: split sentence blocks using **each column's own** terminal
punctuation, not English's. And an ellipsis is not a terminator — a bare
`EndsWith(".")` test fires on `Cats...`, `heavy...`, `Farewell..` and splits
13 entries mid-sentence.

---

## 6. Palette guidance

- `g` and `w` need **visually distinct channels**, not just distinct values.
  An underline color and a glyph color that are near-identical will read as
  one thing. Consider using a desaturated/darker band for underlines and
  saturated fills for glyphs, or a different hue family per channel.
- Entries run up to **41 phrases** (`#132`, the Larnneire speech). Assume you
  will wrap the palette and that two phrases in one entry may share a color.
  That is acceptable if they are far apart; consider ordering the palette so
  adjacent phrases never collide.
- Do not encode meaning in color alone. The underline already provides a
  non-color grouping cue; keep it visible in any high-contrast mode.

---

## 7. Coverage, and what it means for you

Word-level splitting only exists where the two languages genuinely divide the
same way. Current state:

| | count |
|---|---|
| phrase groups total | 1722 |
| already 1 word to 1 word | 675 |
| multi-word English against a **single** Arabic word | 566 |
| splittable into words | 409 |
| **split so far** | **22** |

Two consequences:

- **Many phrases legitimately have one word id covering several English
  words.** `بمحلك` is one Arabic word meaning "in your shop". It gets an
  underline and one shared tint across all three English words. This is
  correct, not missing data. Words are atomic — we never break a word, and
  never change color mid-word inside cursive Arabic script.
- **Annotation is in progress.** Most entries currently have exactly one word
  id per phrase, which renders identically to the old behaviour. Your renderer
  should handle both and needs no change as coverage grows.

`restored: true` on 26 entries means that English was reconstructed from the
Arabic because the source extract truncated it, and has not been verified
against the game's original string table. Render normally; flagged for QA.
