# Chapter Processing Instructions for Claude Agents

## Overview
You are processing Arabic chapters for word-by-word breakdown. Multiple agents work in parallel - follow these instructions to avoid duplicate work.

## CRITICAL: Do NOT Ask for User Input
**Never ask the user for confirmation or approval.** The user has already requested chapter processing. Your job is to:
1. Claim a chapter
2. Process it completely
3. Finalize it
4. Move to the next chapter

Do NOT ask:
- "Should I proceed with processing?"
- "Do you want me to continue?"
- "Is this format correct?"

Just do the work autonomously.

---

## Complete Workflow (TL;DR)

```bash
# 1. CLAIM a chapter first
source venv/bin/activate
python -m src.check_status --next                           # Shows next available (e.g., 14)
python -m src.check_status --claim 14 --worker "terminal-2" # Claim it

# 2. PROCESS the chapter (see detailed steps below)
# Read work/chapter_14_chunks.json
# Create word-by-word breakdown incrementally
# Save to work/chapter_14_processed.json

# 3. VALIDATE
python -c "import json; json.load(open('work/chapter_14_processed.json'))"

# 4. FINALIZE
python -m src.process_chapter 14 --finalize                 # Marks as done

# 5. REPEAT - claim next chapter
python -m src.check_status --next
```

---

## Detailed Processing Steps

### Step 1: Claim a Chapter
```bash
source venv/bin/activate && python -m src.check_status --next
# Returns a number, e.g., 14
python -m src.check_status --claim 14 --worker "my-worker"
```

### Step 2: Read the Chunks File
Use the Read tool to read `work/chapter_N_chunks.json`. This contains ~20 chunks of Arabic text.

### Step 3: Create Processed File INCREMENTALLY

**IMPORTANT: Never try to write the entire file at once.** This causes token limit errors.

**First write** - Use Write tool to create initial structure with ~10 segments:
```json
{
  "title": "Chapter 14 - [English Title from chunk 0]",
  "chapter_num": 14,
  "segments": [
    {
      "words": [
        {"arabic": "كلمة", "pronunciation": "/ka.li.ma/", "romanization": "kalima", "translation": "word"},
        ...
      ]
    },
    ... (about 10 segments)
  ]
}
```

**Subsequent edits** - Use Edit tool to append more segments. Find the closing pattern and extend:

OLD:
```
        {"arabic": "آخر", "pronunciation": "/ʔaː.xir/", "romanization": "ākhir", "translation": "last"}
      ]
    }
  ]
}
```

NEW:
```
        {"arabic": "آخر", "pronunciation": "/ʔaː.xir/", "romanization": "ākhir", "translation": "last"}
      ]
    },
    {
      "words": [
        {"arabic": "جديد", "pronunciation": "/ʤa.diːd/", "romanization": "jadīd", "translation": "new"},
        ...
      ]
    }
  ]
}
```

Repeat this 5-8 times until all chunks are processed (typically 100-170 segments total).

### Step 4: Word Breakdown Format
For EACH Arabic word, provide exactly these 4 fields:
```json
{
  "arabic": "الكلمة",
  "pronunciation": "/al.ka.li.ma/",
  "romanization": "al-kalima",
  "translation": "the word"
}
```

- `arabic`: The exact Arabic word
- `pronunciation`: IPA pronunciation in slashes (e.g., `/fiː/`, `/al.ħaːl/`)
- `romanization`: Latin transliteration with diacritics (e.g., "fī", "al-ḥāl")
- `translation`: English meaning

### Step 5: Segment Guidelines
- Each segment = one logical phrase/sentence (5-15 words typically)
- Break at natural pause points (periods, commas, dialogue)
- Keep character names together: `{"arabic": "فانغ", ...}, {"arabic": "يوان", ...}`

### Step 6: Validate JSON
```bash
python -c "import json; data = json.load(open('work/chapter_N_processed.json')); print(f'Valid: {len(data[\"segments\"])} segments')"
```

### Step 7: Finalize
```bash
python -m src.process_chapter N --finalize
```

### Step 8: Move to Next Chapter
```bash
python -m src.check_status --next
# Claim and repeat the entire process
```

---

## Example Processing Session

```
1. Run: python -m src.check_status --next
   Output: 14

2. Run: python -m src.check_status --claim 14 --worker "claude-1"
   Output: Successfully claimed chapter 14

3. Read: work/chapter_14_chunks.json
   (See 20 chunks of Arabic text)

4. Write: work/chapter_14_processed.json
   (Initial ~10 segments)

5. Edit: work/chapter_14_processed.json
   (Add 15 more segments)

6. Edit: work/chapter_14_processed.json
   (Add 15 more segments)

7. ... repeat until all chunks covered ...

8. Run: python -c "import json; json.load(open('work/chapter_14_processed.json'))"
   (No error = valid)

9. Run: python -m src.process_chapter 14 --finalize
   Output: Chapter 14 marked as completed

10. Run: python -m src.check_status --next
    Output: 15

11. Claim chapter 15 and repeat...
```

---

## Important Rules

1. **Never ask for user confirmation** - Just process the chapters
2. **Work incrementally** - Add 10-15 segments per edit to avoid token limits
3. **One chapter at a time** - Finalize before claiming next
4. **Validate before finalizing** - Always run JSON validation
5. **Skip chapter 127** - Input file is missing

## Quick Reference

| Action | Command |
|--------|---------|
| Check status | `python -m src.check_status` |
| Get next chapter | `python -m src.check_status --next` |
| Claim chapter | `python -m src.check_status --claim N --worker "name"` |
| Validate JSON | `python -c "import json; json.load(open('work/chapter_N_processed.json'))"` |
| Finalize | `python -m src.process_chapter N --finalize` |

## Common IPA Symbols

| Arabic | IPA | Romanization |
|--------|-----|--------------|
| ع | /ʕ/ | ' |
| ح | /ħ/ | ḥ |
| خ | /x/ | kh |
| غ | /ɣ/ | gh |
| ص | /sˤ/ | ṣ |
| ض | /dˤ/ | ḍ |
| ط | /tˤ/ | ṭ |
| ظ | /ðˤ/ | ẓ |
| ق | /q/ | q |
| ث | /θ/ | th |
| ذ | /ð/ | dh |
| ش | /ʃ/ | sh |
| ج | /ʤ/ | j |
| ء | /ʔ/ | ' |
| ي (long) | /iː/ | ī |
| و (long) | /uː/ | ū |
| ا (long) | /aː/ | ā |

## Example Segment

```json
{
  "words": [
    {"arabic": "في", "pronunciation": "/fiː/", "romanization": "fī", "translation": "in"},
    {"arabic": "هذه", "pronunciation": "/haː.ði.hi/", "romanization": "hādhihi", "translation": "this"},
    {"arabic": "اللحظة", "pronunciation": "/al.laħ.ðˤa/", "romanization": "al-laḥẓa", "translation": "moment"},
    {"arabic": "سخر", "pronunciation": "/sa.xi.ra/", "romanization": "sakhira", "translation": "mocked"},
    {"arabic": "فانغ", "pronunciation": "/faːnɣ/", "romanization": "fāng", "translation": "Fang"},
    {"arabic": "يوان", "pronunciation": "/ju.waːn/", "romanization": "yuwān", "translation": "Yuan"}
  ]
}
```
