# Arabic dialogue alignment

Data and tooling for the two-level colored alignment in the NPC dialogue panel.

## If you are implementing the underline renderer, start here

Read **`Arabic_Alignment_RENDERER_GUIDE.md`**. It covers why the mapping exists,
a worked example, the rendering rules, the invariants you can rely on, palette
guidance, and the one trap that has already caused a shipped bug.

Then skim **`Arabic_Dialogue_ALIGNMENT_SPEC.md`** for the exact JSON shape.

You do not need the other files unless you are changing the data.

## What the data means, in one paragraph

Each dialogue entry has three columns (Arabic, latinization, English) split into
segments. Every segment carries `g` and `w`. **`g` is the phrase** — the unit of
meaning that survives translation, intended to render as a shared colored
**underline** across all three columns. **`w` is the word** — an individual token
matched 1:1 across columns, intended to render as the **text color**. Two visual
channels answering two different questions: which chunk maps to which chunk, and
which word means which word.

`w == 0` means the word has no counterpart in the other columns (Arabic aspect
markers, complementizers; the English copula). Render neutral, still underlined.

## Current state

| | |
|---|---|
| Phrase-level coloring (`g`) | implemented in `ArabicAlignment.cs` |
| Word-level coloring (`w`) | **not implemented** |
| Phrase underline | **not implemented** |

The data is complete: 277 entries, 1722 phrases, 274 of them split into
individual word units, 163 neutral words.

## Files

| File | Role |
|---|---|
| `Arabic_Dialogue_Align.txt` | **Source of truth for grouping.** Hand-authored. Edit this. |
| `Arabic_Dialogue_Review.txt` | **Source of truth for text.** The corrected translations. |
| `build_alignment.py` | Generator + validator. Run after any edit. |
| `Arabic_Alignment_RENDERER_GUIDE.md` | For the renderer engineer. |
| `Arabic_Dialogue_ALIGNMENT_SPEC.md` | Format contract, JSON shape, invariants. |
| `Arabic_Alignment_ANNOTATION_RULES.md` | Conventions, for extending the corpus. |

## Regenerating

```
cd Support/ArabicAlignment
python3 build_alignment.py --dir .
cp Arabic_Dialogue_Align.json ../../OpenNefia.Core/Resources/Arabic/
```

Never hand-edit the JSON. The generator enforces six invariants and fails the
build rather than emitting inconsistent data — it has caught a split that
silently inserted a space into `St.Jure`, orphaned word ids, and non-contiguous
indices. If it rejects your edit, the edit is wrong.

## History

| Commit | |
|---|---|
| `24094d7f` | Original phrase-level coloring |
| `58f8c03f` | Renderer fix: index-mapped columns were deleting Arabic words |
| `1176bc72` | Word level added (`w`), plus this tooling and the docs |

## Known gap

The invariants verify **structure, not meaning**. They confirm that every word
claimed on one side has a partner on the other; they cannot confirm that
`أزرار` actually means "keys". No native Jordanian speaker has reviewed the
semantic pairings. `Arabic_Alignment_ANNOTATION_RULES.md` documents the
conventions used so a reviewer can audit against stated rules rather than
guessing at intent.
