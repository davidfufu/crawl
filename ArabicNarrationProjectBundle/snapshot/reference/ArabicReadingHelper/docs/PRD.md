# Product Requirements Document: Arabic Reading Helper

## Overview

**Product Name:** Arabic Reading Helper
**Version:** 1.0
**Author:** David Fu
**Last Updated:** January 2026

### Vision
A tool that transforms Arabic text into a comprehensive learning experience by displaying four synchronized layers: the original Arabic script, pronunciation guide, romanization (transliteration), and English translation.

### Problem Statement
Learning to read Arabic is challenging because:
- Arabic script is unfamiliar to English speakers
- Pronunciation rules are complex
- There's no easy way to see Arabic text alongside its pronunciation, transliteration, and meaning simultaneously
- Existing tools typically only provide translation, not the full learning context

### Target User
- Arabic language learners (beginner to intermediate)
- Users who have Arabic texts (books, articles) they want to study
- Self-directed learners who prefer reading-based learning

---

## Core Features

### 1. Text Input
- **F1.1:** Accept Arabic text from `.txt` files
- **F1.2:** Support copy-paste input of Arabic text
- **F1.3:** Handle right-to-left (RTL) text properly
- **F1.4:** Preserve paragraph and sentence structure

### 2. Four-Layer Display
For each segment of text, display:

| Layer | Description | Example |
|-------|-------------|---------|
| **Arabic** | Original Arabic script | السَّلَامُ عَلَيْكُمْ |
| **Pronunciation** | IPA or simplified phonetic guide | /as.sa.laː.mu ʕa.laj.kum/ |
| **Romanization** | Latin letter transliteration | as-salāmu ʿalaykum |
| **Translation** | English meaning | Peace be upon you |

### 3. Reading Experience
- **F3.1:** Display text in readable, scrollable format
- **F3.2:** Segment text by sentence or phrase for clarity
- **F3.3:** Highlight current reading position (optional)
- **F3.4:** Adjustable font sizes for each layer
- **F3.5:** Toggle individual layers on/off

### 4. Navigation
- **F4.1:** Page/chapter navigation for longer texts
- **F4.2:** Bookmark positions for later return
- **F4.3:** Search within text (Arabic or English)

### 5. Export
- **F5.1:** Export annotated text to PDF
- **F5.2:** Export to HTML for web viewing
- **F5.3:** Save progress/annotations

---

## Technical Requirements

### Input Processing
- Parse UTF-8 encoded Arabic text
- Handle Arabic diacritics (tashkeel/harakat)
- Segment text into sentences using Arabic punctuation

### Transliteration Engine
- Use standardized romanization system (ISO 233 or simplified)
- Handle special characters: ع (ʿayn), ء (hamza), etc.
- Preserve word boundaries

### Translation
- Integration with translation API (options below)
- Sentence-level translation for context
- Cache translations to reduce API calls

### Pronunciation
- Generate IPA or simplified phonetic representation
- Account for Arabic phonemes not in English

---

## User Interface Options

### Option A: Web Application
**Pros:** Cross-platform, shareable, familiar interface
**Cons:** Requires hosting, more complex setup
**Tech Stack:** React/Vue + Node.js backend

### Option B: Desktop Application
**Pros:** Works offline, native performance
**Cons:** Platform-specific builds needed
**Tech Stack:** Electron, Tauri, or Python (Tkinter/PyQt)

### Option C: Command-Line Interface + HTML Output
**Pros:** Simple to build, flexible output
**Cons:** Less interactive
**Tech Stack:** Python scripts generating HTML

### Recommended: Option C for MVP, Option A for full product
Start with a Python-based CLI that processes text and generates static HTML pages. Iterate to a full web app if the tool proves useful.

---

## Data Flow

```
┌─────────────┐     ┌──────────────────┐     ┌─────────────────┐
│ Arabic Text │────▶│ Processing Engine │────▶│ Four-Layer View │
│   (.txt)    │     │                  │     │   (HTML/Web)    │
└─────────────┘     └──────────────────┘     └─────────────────┘
                            │
                            ▼
                    ┌───────────────┐
                    │ External APIs │
                    │ - Translation │
                    │ - Transliter. │
                    └───────────────┘
```

---

## API/Service Options

### Translation
| Service | Pros | Cons |
|---------|------|------|
| Google Translate API | High quality, reliable | Costs money at scale |
| DeepL API | Excellent quality | Limited Arabic support |
| OpenAI/Claude API | Context-aware | More expensive per call |
| LibreTranslate | Free, self-hosted | Lower quality |

### Transliteration
| Service | Pros | Cons |
|---------|------|------|
| `arabic_reshaper` + custom | Full control | Need to build rules |
| Camel Tools | Academic quality | Complex setup |
| Google Transliterate | Easy API | May be deprecated |

### Recommendation
Use **Claude API** for both translation and transliteration in a single call. This provides:
- Context-aware translation
- Consistent romanization
- Pronunciation guidance
- All in one API call per text segment

---

## Success Metrics

1. **Usability:** User can load a text file and view all four layers within 30 seconds
2. **Accuracy:** Translation and transliteration match user expectations 90%+ of time
3. **Performance:** Process and display a page of text (500 words) in under 10 seconds
4. **Learning Value:** User reports improved Arabic reading comprehension

---

## MVP Scope (Phase 1)

### In Scope
- Load Arabic text from `.txt` file
- Process text sentence-by-sentence
- Generate all four layers using Claude API
- Output to styled HTML file
- Basic navigation (scroll, page sections)

### Out of Scope (Future Phases)
- User accounts and progress tracking
- Audio pronunciation
- Vocabulary lists and flashcards
- Mobile app
- Offline mode
- Multiple text format support (PDF, EPUB)

---

## Risks and Mitigations

| Risk | Impact | Mitigation |
|------|--------|------------|
| API costs for long texts | High | Implement caching, process in batches |
| Translation quality issues | Medium | Allow user corrections, use context |
| Arabic rendering issues | Medium | Test with multiple fonts, use standard libraries |
| Complex Arabic grammar | Low | Start with simpler texts, iterate |

---

## Glossary

- **Transliteration/Romanization:** Converting Arabic script to Latin letters
- **Tashkeel/Harakat:** Diacritical marks in Arabic showing vowels
- **RTL:** Right-to-left text direction
- **IPA:** International Phonetic Alphabet
