# Chapter Navigation & Parallel Processing Plan

## Part 1: UI Enhancements

### 1.1 Chapter Selector Dropdown
Add a dropdown in the header that lists all available chapters:
```html
<div class="chapter-selector">
    <label for="chapter-select">Chapter:</label>
    <select id="chapter-select">
        <option value="1">Chapter 1 - قلب شيطان لم يندم</option>
        <option value="2">Chapter 2 - العودة في الزمن</option>
        ...
    </select>
</div>
```

### 1.2 Previous/Next Chapter Buttons
Add navigation buttons alongside the chapter selector:
```html
<div class="chapter-nav">
    <button id="prev-chapter" title="Previous Chapter">← Prev</button>
    <button id="next-chapter" title="Next Chapter">Next →</button>
</div>
```

### 1.3 Implementation Approach
**Option A: Static HTML per chapter (Recommended)**
- Each chapter is a standalone HTML file
- Navigation buttons link to adjacent chapter files
- Chapter dropdown links to specific chapter files
- Fastest loading, works offline, simple

**Option B: Single-page with dynamic loading**
- One HTML file loads chapter JSON dynamically
- More complex, requires all JSON files accessible
- Better for very large books

**Recommendation:** Option A - Generate standalone HTML files with embedded navigation.

### 1.4 Files to Modify
- `templates/reader.html` - Add navigation UI elements
- `templates/styles.css` - Style the navigation components
- `src/build.py` - Pass chapter metadata (current, total, prev/next) to template
- `src/generator.py` - Update to include chapter navigation data

---

## Part 2: Parallel Batch Processing

### 2.1 Processing Architecture
```
┌─────────────────────────────────────────────────────────────┐
│                    Master Script                              │
│  (Coordinates work, tracks progress, manages chapter list)   │
└─────────────────────────────────────────────────────────────┘
                              │
         ┌────────────────────┼────────────────────┐
         ▼                    ▼                    ▼
┌─────────────────┐  ┌─────────────────┐  ┌─────────────────┐
│   Terminal 1    │  │   Terminal 2    │  │   Terminal 3    │
│  Chapters 1-66  │  │ Chapters 67-132 │  │ Chapters 133-198│
│                 │  │                 │  │                 │
│  Worker Script  │  │  Worker Script  │  │  Worker Script  │
└─────────────────┘  └─────────────────┘  └─────────────────┘
```

### 2.2 Worker Script Design (`src/process_chapter.py`)
Each worker processes a single chapter:
1. Read chapter text file from `input/`
2. Split into chunks
3. Process each chunk with Claude (via API or interactive prompts)
4. Save processed JSON to `work/`
5. Build HTML to `output/`
6. Mark chapter as complete in status file

### 2.3 Parallel Execution Strategy

**Approach 1: File-based locking (Simple)**
```bash
# Terminal 1
python -m src.batch_process --start 1 --end 66

# Terminal 2
python -m src.batch_process --start 67 --end 132

# Terminal 3
python -m src.batch_process --start 133 --end 198
```

**Approach 2: Queue-based (More robust)**
- Master script creates a queue file with all chapters
- Workers claim chapters from queue atomically
- Better load balancing if some chapters are longer

### 2.4 Status Tracking
Create `work/processing_status.json`:
```json
{
  "total_chapters": 198,
  "completed": [1, 2, 3],
  "in_progress": {"4": "terminal-1", "5": "terminal-2"},
  "failed": [],
  "pending": [6, 7, 8, ...]
}
```

### 2.5 Scripts to Create

1. **`src/batch_process.py`** - Main batch processor
   - Takes chapter range as arguments
   - Processes chapters sequentially within its range
   - Updates status file
   - Handles errors gracefully

2. **`src/process_chapter.py`** - Single chapter processor
   - Prepares chunks
   - Sends to Claude for processing
   - Saves results
   - Can run standalone or be called by batch_process

3. **`src/check_status.py`** - Status monitor
   - Shows progress across all terminals
   - Lists completed/pending/failed chapters

---

## Part 3: Processing Without API Key

Since you don't have direct API access but can use Claude Code:

### 3.1 Semi-Automated Approach
Create a script that:
1. Prepares a chapter's chunks
2. Outputs formatted prompts to clipboard/file
3. You paste into Claude Code
4. Claude Code outputs JSON
5. Script saves the JSON and builds HTML

### 3.2 Fully Automated with Claude Code
Use Claude Code's ability to:
1. Read input files
2. Process Arabic text (as I'm doing now)
3. Write output files

**Script generates commands like:**
```bash
# In each terminal, run:
claude-code "Process chapters 1-50 from input/ directory. For each chapter:
1. Read the Arabic text
2. Create word-by-word breakdown with IPA, romanization, translation
3. Save to work/<chapter>_processed.json
4. Build HTML to output/"
```

---

## Part 4: Implementation Order

### Phase 1: Create batch processing scripts
1. Create `src/process_chapter.py` - single chapter processor
2. Create `src/batch_process.py` - batch coordinator
3. Create `src/check_status.py` - progress monitor

### Phase 2: Update UI for navigation
4. Update `templates/reader.html` - add navigation elements
5. Update `templates/styles.css` - style navigation
6. Update `src/build.py` - pass chapter metadata
7. Update `src/generator.py` - handle chapter list

### Phase 3: Process all chapters
8. Run batch processors in parallel across multiple terminals
9. Monitor progress with status checker
10. Re-run failed chapters if any

---

## Estimated Parallel Processing Time

With 3 terminals running simultaneously:
- 198 chapters ÷ 3 = 66 chapters per terminal
- Processing depends on Claude's response time
- Estimated: Significantly faster than sequential

## File Structure After Implementation

```
ArabicReadingHelper/
├── input/
│   ├── Reverend Insanity 1 Arabic_chapter_1.txt
│   ├── Reverend Insanity 1 Arabic_chapter_2.txt
│   └── ... (198 chapter files)
├── work/
│   ├── processing_status.json
│   ├── chapter_1_processed.json
│   ├── chapter_2_processed.json
│   └── ... (198 processed files)
├── output/
│   ├── chapter_1.html
│   ├── chapter_2.html
│   └── ... (198 HTML files)
└── src/
    ├── process_chapter.py (NEW)
    ├── batch_process.py (NEW)
    └── check_status.py (NEW)
```
