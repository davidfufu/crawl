# Annotation rules: word-level splitting

Rules for adding word indices (`.k`) to `Arabic_Dialogue_Align.txt`.
Derived from 141 groups already annotated. Follow these exactly — the corpus
must be internally consistent or the colors teach contradictory things.

## The two levels

`{g.k|text}` — `g` is the phrase (shared underline), `k` is the word index
within that phrase (text color). `.k` omitted means `.1`.

Your job: take phrases currently written `{7|a few minutes ago.}` and split
them into word units where English and Arabic genuinely divide the same way.

```
BEFORE  EN: {7|a few minutes ago.}   AR: {7|قبل كم دقيقة}
AFTER   EN: {7.1|a few} {7.2|minutes} {7.3|ago.}
        AR: {7.3|قبل}   {7.1|كم}      {7.2|دقيقة}
```

## Hard rules (the builder rejects violations)

1. **Never change any text.** Only add `.k` and split segments at existing
   space boundaries. Joining all segment text must reproduce the line exactly.
2. **AR and LA must stay structurally identical** — same segment count, same
   order, same `(g,k)` on each. If you split the Arabic, split the
   latinization the same way.
3. **Word closure**: every `(g,k)` with `k>0` on one side must exist on the
   other. An English word id with no Arabic partner is an error, and vice versa.
4. **Contiguity**: within a phrase, non-zero `k` must run `1..M` with no gaps.
   If you collapse a split, renumber.
5. **Never split an Arabic word.** Words are atomic. `بمحلك` ("in your shop")
   is one segment, full stop. No color changes inside cursive script.

## `k = 0` means no counterpart

Use it for words that genuinely have no partner. They stay under the phrase
underline but render neutral. Common cases:

| Arabic | why `k=0` |
|---|---|
| `عم` | progressive aspect marker; English has no word |
| `إنو` `إنك` `إنهم` | complementizer; English drops "that" |
| `اللي` | relative pronoun where English omits it |
| `حالك` `حاله` | reflexive in verb idioms (`تعّبت حالك`) |
| `ياها` | resumptive object pronoun |
| `في` | existential "there is" when English has no word for it |

English side: the copula `is`/`are`, dummy `do`, articles `a`/`the` when Arabic
expresses them by juxtaposition.

## The pattern you will hit most: noun-first inversion

Arabic puts the head noun first and trails the adjective. English does the
reverse. The tints must cross:

```
EN: {13.2|new}    {13.1|ruins}
AR: {13.1|أطلال}  {13.2|جديدة}
```

## The pattern that causes most errors: fused possessives and articles

Arabic hangs the possessive suffix on the noun, so English splits
**discontinuously** around the adjective. A `k` may repeat in a column.

```
EN: {15.1|your} {15.2|current} {15.1|level.}
AR: {15.1|مستواك}              {15.2|الحالي.}
```

Same for fused prepositions and articles — `بأدنى` is "at the lowest" in one
word, `وصندوق` is "and the chest", `بالمدى` is "at the range":

```
EN: {16.1|at} {16.2|close} {16.1|range.}
AR: {16.1|بالمدى}          {16.2|القريب.}
```

**Before splitting, count the Arabic words.** If English has more content words
than Arabic has words, some English words must share an id. Do not invent an
Arabic partner that isn't there.

## Two Arabic words, one English concept

The reverse also happens. Both Arabic words take the same `k`:

```
EN: {24.1|scroll} {24.0|of} {24.2|uncurse}
AR: {24.1|لفيفة}  {24.2|فك} {24.2|اللعنة}
```

## When NOT to split

- Arabic is a single word (`بمحلك`, `بقراءة`, `والسهام`) — leave the phrase as
  one unit even if English has several words.
- The pair is an idiom that doesn't decompose (`خد بالك` = "Note that",
  `يا زفت` = "Oh crap" is fine to split, but `مع إنو` = "despite the fact
  that" is not). When in doubt, leave it whole. A missing split is harmless;
  a wrong pairing teaches the learner something false.
- Proper nouns already 1:1.

## Latinization key (for reading the Arabic)

`h`=ح `kh`=خ `gh`=غ `sh`=ش `th`=ث `dh`=ذ `s`=ص `d`=ض `t`=ط `z`=ظ
`'`=ع and hamza `q`=ق. Long vowels `aa`/`ee`/`oo`.

## Verify before returning

Mentally check each phrase you touched:
- same set of non-zero `k` on the English and Arabic sides
- `k` runs 1..M with no gaps
- AR and LA split at the same points
- no text added, removed, or reordered
