# Dynamic Chapter Loading Feature

## Overview
Successfully implemented dynamic chapter loading system that loads chapter data from JSON files instead of generating static HTML files for each chapter.

## Implementation

### Files Created

1. **output/reader.html** - Main dynamic reader page
   - Single HTML file that loads all chapters dynamically
   - No page reload needed when switching chapters
   - Clean, modern interface with all original features preserved

2. **output/reader.js** - JavaScript for dynamic loading and interactivity
   - Fetches chapter list on page load
   - Dynamically loads chapter JSON data
   - Renders content on-the-fly
   - Handles all interactions (TTS, highlighting, navigation)

3. **output/chapter_list.json** - Index of all available chapters
   - Contains metadata for 45 available chapters
   - Includes chapter numbers, titles, and file paths
   - Auto-generated from processed chapter JSON files

4. **output/styles.css** - Copied from templates
   - Same styling as original static pages

## Features Preserved

All original features are maintained:

- ✅ **Layer Toggles** - Show/hide Arabic, pronunciation, romanization, translation, aligned Arabic
- ✅ **Font Selection** - 10 different Arabic font options (traditional and modern)
- ✅ **Word-by-word coloring** - Pastel color highlights for each word across all layers
- ✅ **Hover synchronization** - Hovering over a word highlights it in all layers
- ✅ **Text-to-Speech** - Play individual words or entire segments with highlighting
- ✅ **Letter Breakdown** - Click Arabic words to see detailed letter analysis
- ✅ **Chapter Navigation** - Prev/Next buttons and dropdown selector
- ✅ **URL hash navigation** - Share direct links to specific chapters (e.g., reader.html#42)
- ✅ **Font preference persistence** - Selected font saved to localStorage

## Usage

### Starting the Server

```bash
cd output
python3 -m http.server 8000
```

Then open: http://localhost:8000/reader.html

### Navigation

- **Chapter Dropdown** - Select any chapter from the list
- **Prev/Next Buttons** - Navigate sequentially through chapters
- **URL Hash** - Direct link to chapter: `reader.html#49` loads Chapter 49

## Advantages Over Static HTML

1. **Single File** - One `reader.html` instead of 198+ static HTML files
2. **No Page Reload** - Instant chapter switching without page refresh
3. **Smaller Storage** - Only JSON data files needed (no HTML duplication)
4. **Easy Updates** - Modify reader.html once to update all chapters
5. **Better Performance** - Lazy loading of chapter data
6. **Shareable Links** - URL hash allows direct chapter linking

## File Structure

```
output/
├── reader.html           # Main dynamic reader (NEW)
├── reader.js            # JavaScript for dynamic loading (NEW)
├── styles.css           # CSS styling (copied from templates)
├── chapter_list.json    # Chapter index (NEW)
└── data/
    ├── chapter_1.json   # Chapter data files
    ├── chapter_2.json
    ├── ...
    └── chapter_46.json
```

## How It Works

1. **Page Load**
   - Fetches `chapter_list.json` to get available chapters
   - Populates dropdown with chapter titles
   - Loads first chapter or chapter from URL hash

2. **Chapter Selection**
   - User selects chapter from dropdown or clicks Prev/Next
   - JavaScript fetches corresponding JSON file (e.g., `data/chapter_42.json`)
   - DOM is dynamically updated with new content
   - URL hash is updated for sharing

3. **Content Rendering**
   - Segments are created as DOM elements
   - Word coloring and event listeners are applied
   - Layer toggles, TTS, and other features are initialized

## Browser Compatibility

- Requires modern browser with ES6+ support
- Tested features:
  - Fetch API for loading JSON
  - SpeechSynthesis API for TTS
  - LocalStorage for preferences
  - URL hash navigation

## Next Steps

The static HTML generation system (build.py, generator.py) still exists and can be used if needed. The dynamic reader is now the recommended way to view chapters, offering a better user experience with instant navigation and no page reloads.

To generate more chapters, continue using the existing workflow:
```bash
python -m src.check_status --next
python -m src.check_status --claim N --worker "name"
# Process chapter...
python -m src.process_chapter N --finalize
```

New chapters will automatically appear in the dynamic reader after regenerating chapter_list.json:
```bash
python3 << 'EOF'
import json
from pathlib import Path

data_dir = Path('output/data')
chapter_files = sorted(data_dir.glob('chapter_*.json'), key=lambda p: int(p.stem.split('_')[1]))

chapter_list = []
for chapter_file in chapter_files:
    with open(chapter_file, 'r', encoding='utf-8') as f:
        data = json.load(f)
        chapter_list.append({
            'num': data['chapter_num'],
            'title': data['title'],
            'file': f'data/chapter_{data["chapter_num"]}.json'
        })

with open('output/chapter_list.json', 'w', encoding='utf-8') as f:
    json.dump({
        'total_chapters': 198,
        'available_chapters': len(chapter_list),
        'chapters': chapter_list
    }, f, ensure_ascii=False, indent=2)
EOF
```
