# Arabic Reading Helper

A tool that transforms Arabic text into a comprehensive learning experience by displaying four synchronized layers: **Arabic script**, **pronunciation**, **romanization**, and **English translation**.

## Project Status

**Current Phase:** Planning Complete - Ready for Implementation

## Quick Start

1. Read the documentation in order:
   - `docs/PRD.md` - What we're building and why
   - `docs/TECHNICAL_SPEC.md` - How we're building it
   - `docs/PROJECT_BREAKDOWN.md` - Task-by-task implementation plan
   - `docs/CLAUDE_USAGE_GUIDE.md` - How to use Claude for development

2. Start implementation with Phase 1, Task 1.1 (Project Setup)

## Documentation

| Document | Purpose |
|----------|---------|
| [PRD.md](docs/PRD.md) | Product requirements, features, user stories |
| [TECHNICAL_SPEC.md](docs/TECHNICAL_SPEC.md) | Architecture, modules, data models |
| [PROJECT_BREAKDOWN.md](docs/PROJECT_BREAKDOWN.md) | Phased task list with checkboxes |
| [CLAUDE_USAGE_GUIDE.md](docs/CLAUDE_USAGE_GUIDE.md) | How to use Claude Code for development |

## Example Usage (After Implementation)

```bash
# Process an Arabic text file
python src/main.py input/my_arabic_book.txt output/reader.html

# Open the generated HTML in your browser
open output/reader.html
```

## Example Output

For the Arabic text: **السَّلَامُ عَلَيْكُمْ**

| Layer | Content |
|-------|---------|
| Arabic | السَّلَامُ عَلَيْكُمْ |
| Pronunciation | /as.sa.laː.mu ʕa.laj.kum/ |
| Romanization | as-salāmu ʿalaykum |
| Translation | Peace be upon you |

## Tech Stack

- **Python 3.11+** - Core language
- **Claude API** - Translation, transliteration, pronunciation
- **Jinja2** - HTML templating
- **HTML/CSS/JS** - Reader interface

## License

MIT
