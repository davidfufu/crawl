# Claude Usage Guide for Arabic Reading Helper Development

This guide explains how to effectively use Claude (both Claude Code CLI and claude.ai) to develop this project across multiple terminal sessions.

---

## Overview: Two Ways to Use Claude

### 1. Claude Code (CLI) - For Implementation
Use Claude Code in your terminal for hands-on development:
- Writing and editing code
- Running commands
- Testing and debugging
- File operations

### 2. Claude.ai (Web) - For Planning & Discussion
Use claude.ai in your browser for:
- Architecture discussions
- Problem-solving complex logic
- Reviewing approaches
- Long-form explanations

---

## Setting Up Multiple Claude Code Sessions

### Why Multiple Terminals?
You can run multiple Claude Code instances for parallel work:

```
Terminal 1: Main development (writing code)
Terminal 2: Testing and debugging
Terminal 3: Documentation and research
```

### Starting Claude Code
```bash
# In each terminal, navigate to project directory first
cd ~/Documents/ArabicReadingHelper

# Then start Claude Code
claude
```

### Context Sharing Between Sessions
Each Claude Code session is independent. To share context:

1. **Reference the documentation** - Point Claude to the docs:
   ```
   You: "Read the PRD at docs/PRD.md and help me implement the parser"
   ```

2. **Reference specific files**:
   ```
   You: "Look at src/parser.py and add the sentence segmentation function"
   ```

3. **Use git status as context**:
   ```
   You: "Run git status and continue from where we left off"
   ```

---

## Recommended Workflow

### Phase 1 Development Workflow

#### Session 1: Main Development
```
You: "I'm building the Arabic Reading Helper. Please read docs/PRD.md and
     docs/TECHNICAL_SPEC.md to understand the project. Let's start with
     Phase 1, Task 1.1: Project Setup"

Claude: [Reads docs, creates project structure]

You: "Now let's implement the parser (Task 1.2). Create src/parser.py with
     the ArabicTextParser class"

Claude: [Implements parser]

You: "Write tests for the parser in tests/test_parser.py"

Claude: [Writes tests]
```

#### Session 2: Testing (Parallel)
```
You: "Run the parser tests and report any failures"

Claude: [Runs pytest, reports results]

You: "The sentence segmentation is failing on this Arabic text: [paste text].
     Debug why"

Claude: [Investigates and suggests fixes]
```

---

## Effective Prompts for Each Phase

### Phase 1.1: Project Setup
```
"Set up the Python project structure as defined in docs/TECHNICAL_SPEC.md.
Create the directory structure, requirements.txt, and configuration files."
```

### Phase 1.2: Parser
```
"Implement src/parser.py following the specification in TECHNICAL_SPEC.md.
The parser should:
1. Load Arabic text files (UTF-8)
2. Segment text into sentences using Arabic punctuation (، . ؟ ! ؛)
3. Create chunks under 500 characters respecting sentence boundaries"
```

### Phase 1.3: Claude API Integration
```
"Implement src/processor.py that calls the Claude API to process Arabic text.
For each text segment, it should return: arabic, pronunciation, romanization,
and translation. Use the prompt template from TECHNICAL_SPEC.md."
```

### Phase 1.4: HTML Generator
```
"Implement src/generator.py using Jinja2 templates. Create templates in
templates/ directory. The output HTML should display all four text layers
with proper Arabic RTL support and styling."
```

### Phase 1.5: Main Pipeline
```
"Create src/main.py that ties everything together. It should:
1. Accept input/output file paths as CLI arguments
2. Load and parse the Arabic text
3. Process each chunk through the Claude API
4. Generate the HTML output
Add a --help option documenting usage."
```

---

## Handling Specific Tasks

### For Complex Logic
Ask Claude to explain before implementing:
```
"Before writing code, explain how you would implement Arabic sentence
segmentation considering:
- Multiple punctuation marks
- Text with and without diacritics
- Mixed Arabic/English content"
```

### For Debugging
Provide full context:
```
"I'm getting this error when processing Arabic text:
[paste error]

The relevant code is in src/processor.py. The input text was:
[paste sample]

Debug this issue."
```

### For Code Review
```
"Review src/parser.py for:
1. Edge cases I might have missed
2. Performance issues
3. Arabic-specific handling issues"
```

---

## Task-by-Task Claude Prompts

Use these copy-paste prompts for each task:

### Task 1.1.1 - Initialize Project
```
Read docs/TECHNICAL_SPEC.md and create the complete directory structure
for the Arabic Reading Helper project. Don't create the Python files yet,
just the folders and __init__.py files.
```

### Task 1.1.3 - Requirements
```
Create requirements.txt with all Python dependencies needed for this project:
- anthropic (Claude API)
- python-dotenv
- jinja2
Include version constraints.
```

### Task 1.2.1-1.2.4 - Parser Implementation
```
Implement src/parser.py with the ArabicTextParser class. Include:
- load_file(): Load UTF-8 text, handle BOM
- segment_sentences(): Split on Arabic punctuation marks
- create_chunks(): Create API-sized chunks (max 500 chars)

Add docstrings and type hints. Handle edge cases like empty files.
```

### Task 1.3.1-1.3.5 - Processor Implementation
```
Implement src/processor.py with the ArabicProcessor class:
- __init__(api_key): Initialize Claude client
- process_text(arabic_text): Return dict with arabic, pronunciation,
  romanization, translation
- process_batch(chunks): Process multiple chunks with rate limiting

Use the prompt template from TECHNICAL_SPEC.md. Parse JSON responses.
Add error handling for API failures.
```

### Task 1.4.1-1.4.4 - HTML Generator
```
Create the HTML generator:
1. templates/base.html - Base template with CSS links
2. templates/reader.html - Main reader layout
3. templates/styles.css - Four-layer styling with RTL support
4. src/generator.py - HTMLGenerator class using Jinja2

Use Google Fonts for Amiri (Arabic font). Make it mobile-responsive.
```

### Task 1.5.1-1.5.4 - Main Pipeline
```
Create src/main.py that:
1. Parses CLI arguments: input_file, output_file, --api-key (optional,
   defaults to env var)
2. Loads and parses input text
3. Processes all chunks (with progress output)
4. Generates HTML to output file
5. Prints success message with output path

Test with a sample Arabic text.
```

---

## Managing Long Sessions

### Saving Progress
Before ending a session:
```
"Summarize what we've completed and what's left to do.
Update the task checklist in docs/PROJECT_BREAKDOWN.md"
```

### Resuming Work
Starting a new session:
```
"I'm continuing work on the Arabic Reading Helper.
Read docs/PROJECT_BREAKDOWN.md to see current progress.
Let's pick up with the next incomplete task."
```

### Context Window Limits
If Claude loses context:
```
"Read these files to restore context:
1. docs/PRD.md
2. docs/TECHNICAL_SPEC.md
3. src/main.py
Then help me with [specific task]"
```

---

## Parallel Development Strategy

### Recommended Terminal Split

| Terminal | Purpose | Example Tasks |
|----------|---------|---------------|
| Terminal 1 | Main coding | Writing parser.py, processor.py |
| Terminal 2 | Testing | Running pytest, manual tests |
| Terminal 3 | Research/Docs | API exploration, updating docs |

### Coordinating Work

**Terminal 1 (Coding):**
```
"Implement the basic processor.py without error handling.
I'll add error handling later."
```

**Terminal 2 (Testing):**
```
"Write test cases for processor.py focusing on:
- Valid Arabic text
- Empty input
- Very long input
- Text without diacritics"
```

**Terminal 3 (Research):**
```
"Research the best Claude API prompt for getting accurate Arabic
transliteration. Test different prompt variations and document
which works best."
```

---

## Tips for Effective Claude Usage

### 1. Be Specific
Instead of: "Write the parser"
Use: "Write the segment_sentences method that splits Arabic text on these punctuation marks: ، . ؟ ! ؛"

### 2. Provide Examples
```
"The input text might look like:
'السَّلَامُ عَلَيْكُمْ. كَيْفَ حَالُكُمْ؟'

Expected output after segmentation:
['السَّلَامُ عَلَيْكُمْ.', 'كَيْفَ حَالُكُمْ؟']"
```

### 3. Reference Documentation
```
"Following the architecture in TECHNICAL_SPEC.md, implement..."
```

### 4. Ask for Verification
```
"After implementing, read back the file and confirm it matches
the specification"
```

### 5. Iterate in Chunks
Don't ask for the entire project at once. Work through one task
at a time, testing as you go.

---

## Quick Reference: Common Commands

### Starting Work
```bash
cd ~/Documents/ArabicReadingHelper
claude
```

### First Message (New Session)
```
Read docs/PRD.md and docs/TECHNICAL_SPEC.md.
I'm working on [specific phase/task].
```

### Testing
```
Run pytest tests/ -v and show me any failures
```

### Checking Progress
```
List all Python files in src/ and summarize what each one does
```

### End of Session
```
Commit our changes with a descriptive message summarizing the work
```
