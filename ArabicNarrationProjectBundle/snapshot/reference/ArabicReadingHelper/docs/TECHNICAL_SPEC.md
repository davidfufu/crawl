# Technical Specification: Arabic Reading Helper

## Architecture Overview

```
┌────────────────────────────────────────────────────────────────┐
│                        User Interface                          │
│                    (HTML/CSS/JavaScript)                       │
└─────────────────────────────┬──────────────────────────────────┘
                              │
┌─────────────────────────────▼──────────────────────────────────┐
│                      Python Backend                            │
│  ┌─────────────┐  ┌─────────────┐  ┌─────────────────────────┐ │
│  │ Text Parser │  │ API Client  │  │ HTML Generator          │ │
│  │             │  │ (Claude)    │  │                         │ │
│  └─────────────┘  └─────────────┘  └─────────────────────────┘ │
└─────────────────────────────┬──────────────────────────────────┘
                              │
┌─────────────────────────────▼──────────────────────────────────┐
│                        Data Layer                              │
│  ┌─────────────┐  ┌─────────────┐  ┌─────────────────────────┐ │
│  │ Input Files │  │ Cache (JSON)│  │ Output Files (HTML)     │ │
│  │   (.txt)    │  │             │  │                         │ │
│  └─────────────┘  └─────────────┘  └─────────────────────────┘ │
└────────────────────────────────────────────────────────────────┘
```

---

## Technology Stack

### Core
| Component | Technology | Rationale |
|-----------|------------|-----------|
| Language | Python 3.11+ | Rich text processing libraries, easy API integration |
| API | Anthropic Claude API | Single call for translation + transliteration + pronunciation |
| Output | HTML + CSS | Universal viewing, easy styling, printable |

### Python Dependencies
```
anthropic          # Claude API client
python-dotenv      # Environment variable management
jinja2             # HTML templating
arabic-reshaper    # Arabic text rendering (optional)
python-bidi        # Bidirectional text handling (optional)
```

---

## Directory Structure

```
ArabicReadingHelper/
├── docs/
│   ├── PRD.md
│   ├── TECHNICAL_SPEC.md
│   ├── PROJECT_BREAKDOWN.md
│   └── CLAUDE_USAGE_GUIDE.md
├── src/
│   ├── __init__.py
│   ├── main.py              # Entry point
│   ├── parser.py            # Text parsing and segmentation
│   ├── processor.py         # Claude API integration
│   ├── generator.py         # HTML output generation
│   └── cache.py             # Caching layer
├── templates/
│   ├── base.html            # Base HTML template
│   ├── reader.html          # Main reading view
│   └── styles.css           # Styling
├── input/                   # Place Arabic text files here
├── output/                  # Generated HTML files
├── cache/                   # Cached API responses
├── tests/
│   ├── test_parser.py
│   ├── test_processor.py
│   └── sample_texts/
├── .env.example
├── .gitignore
├── requirements.txt
└── README.md
```

---

## Module Specifications

### 1. parser.py - Text Parser

**Purpose:** Load and segment Arabic text into processable chunks.

```python
class ArabicTextParser:
    def load_file(self, filepath: str) -> str:
        """Load UTF-8 text file, return content."""

    def segment_sentences(self, text: str) -> list[str]:
        """Split text into sentences using Arabic punctuation.

        Arabic sentence endings: ، (comma), . (period), ؟ (question mark),
        ! (exclamation), ؛ (semicolon)
        """

    def segment_paragraphs(self, text: str) -> list[str]:
        """Split text by paragraph breaks."""

    def create_chunks(self, text: str, max_chars: int = 500) -> list[str]:
        """Create chunks for API processing, respecting sentence boundaries."""
```

**Key Considerations:**
- Handle BOM (Byte Order Mark) in text files
- Preserve Arabic diacritics (tashkeel)
- Handle mixed Arabic/English text

### 2. processor.py - Claude API Integration

**Purpose:** Send Arabic text to Claude API and receive structured annotations.

```python
class ArabicProcessor:
    def __init__(self, api_key: str):
        self.client = anthropic.Anthropic(api_key=api_key)

    def process_text(self, arabic_text: str) -> dict:
        """Process Arabic text and return all four layers.

        Returns:
            {
                "arabic": "السَّلَامُ عَلَيْكُمْ",
                "pronunciation": "/as.sa.laː.mu ʕa.laj.kum/",
                "romanization": "as-salāmu ʿalaykum",
                "translation": "Peace be upon you"
            }
        """

    def process_batch(self, chunks: list[str]) -> list[dict]:
        """Process multiple chunks with rate limiting."""
```

**Claude API Prompt Template:**
```
You are an Arabic language expert. For the following Arabic text, provide:
1. The original Arabic text (preserve all diacritics)
2. IPA pronunciation guide
3. Romanization using standard transliteration
4. English translation

Format your response as JSON:
{
  "segments": [
    {
      "arabic": "...",
      "pronunciation": "...",
      "romanization": "...",
      "translation": "..."
    }
  ]
}

Arabic text:
{input_text}
```

### 3. generator.py - HTML Generator

**Purpose:** Create styled HTML output from processed text.

```python
class HTMLGenerator:
    def __init__(self, template_dir: str):
        self.env = jinja2.Environment(
            loader=jinja2.FileSystemLoader(template_dir)
        )

    def generate_reader(self, segments: list[dict], title: str) -> str:
        """Generate complete HTML reader page."""

    def generate_segment_html(self, segment: dict) -> str:
        """Generate HTML for a single text segment."""
```

**HTML Structure per Segment:**
```html
<div class="text-segment">
  <div class="layer arabic" dir="rtl" lang="ar">
    السَّلَامُ عَلَيْكُمْ
  </div>
  <div class="layer pronunciation">
    /as.sa.laː.mu ʕa.laj.kum/
  </div>
  <div class="layer romanization">
    as-salāmu ʿalaykum
  </div>
  <div class="layer translation">
    Peace be upon you
  </div>
</div>
```

### 4. cache.py - Caching Layer

**Purpose:** Cache API responses to reduce costs and enable offline viewing.

```python
class ProcessingCache:
    def __init__(self, cache_dir: str):
        self.cache_dir = cache_dir

    def get_cache_key(self, text: str) -> str:
        """Generate hash-based cache key for text."""

    def get(self, text: str) -> dict | None:
        """Retrieve cached result if exists."""

    def set(self, text: str, result: dict) -> None:
        """Store result in cache."""
```

**Cache Strategy:**
- Use SHA-256 hash of Arabic text as key
- Store as JSON files in cache directory
- Include timestamp for potential expiration

---

## Data Models

### TextSegment
```python
@dataclass
class TextSegment:
    arabic: str
    pronunciation: str
    romanization: str
    translation: str
    source_index: int  # Position in original text
```

### ProcessedDocument
```python
@dataclass
class ProcessedDocument:
    title: str
    source_file: str
    segments: list[TextSegment]
    processed_at: datetime
    total_chunks: int
```

---

## API Integration Details

### Claude API Call
```python
response = client.messages.create(
    model="claude-sonnet-4-20250514",
    max_tokens=4096,
    messages=[
        {
            "role": "user",
            "content": prompt_with_arabic_text
        }
    ]
)
```

### Rate Limiting
- Implement exponential backoff for rate limits
- Process in batches of 5-10 segments
- Add configurable delay between calls (default: 0.5s)

### Error Handling
- Retry on transient errors (429, 500, 503)
- Log failed segments for manual review
- Graceful degradation: show partial results

---

## HTML/CSS Specifications

### Typography
```css
.arabic {
  font-family: 'Amiri', 'Traditional Arabic', 'Arial', serif;
  font-size: 1.8rem;
  line-height: 2.2;
  direction: rtl;
}

.pronunciation {
  font-family: 'Charis SIL', 'Doulos SIL', monospace;
  font-size: 1rem;
  color: #666;
}

.romanization {
  font-family: 'Georgia', serif;
  font-size: 1.1rem;
  font-style: italic;
}

.translation {
  font-family: 'Georgia', serif;
  font-size: 1rem;
}
```

### Responsive Design
- Mobile-first approach
- Adjustable font sizes via CSS variables
- Layer toggle buttons for cleaner view

### Accessibility
- Proper `lang` attributes for screen readers
- `dir="rtl"` for Arabic text
- Sufficient color contrast
- Keyboard navigation support

---

## Configuration

### Environment Variables (.env)
```
ANTHROPIC_API_KEY=sk-ant-...
CACHE_ENABLED=true
CACHE_DIR=./cache
OUTPUT_DIR=./output
DEFAULT_MODEL=claude-sonnet-4-20250514
```

### Configuration File (config.yaml)
```yaml
processing:
  chunk_size: 500
  batch_size: 10
  delay_between_calls: 0.5

output:
  include_pronunciation: true
  include_romanization: true
  theme: light  # light, dark, sepia

fonts:
  arabic: "Amiri"
  latin: "Georgia"
```

---

## Testing Strategy

### Unit Tests
- Text parsing edge cases (empty, very long, mixed content)
- Cache operations (get, set, key generation)
- HTML generation (valid output, proper escaping)

### Integration Tests
- Full pipeline: file → API → HTML
- API response parsing
- Error handling scenarios

### Manual Testing
- Visual review of generated HTML
- Arabic rendering across browsers
- Mobile responsiveness

---

## Performance Considerations

1. **Batch Processing:** Group API calls to reduce overhead
2. **Caching:** Cache all API responses by content hash
3. **Lazy Loading:** For long documents, generate HTML in sections
4. **Compression:** Minify HTML/CSS for production output
