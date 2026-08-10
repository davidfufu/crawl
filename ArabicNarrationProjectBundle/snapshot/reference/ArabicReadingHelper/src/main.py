"""Main entry point for Arabic Reading Helper.

This tool transforms Arabic text into a four-layer learning experience:
1. Original Arabic script
2. IPA pronunciation guide
3. Romanization (transliteration)
4. English translation

Workflow:
    1. Prepare: python -m src.prepare input/mytext.txt
    2. Process: Ask Claude Code to process the chunks
    3. Build:   python -m src.build work/mytext_processed.json
"""

import argparse
import sys


def main():
    """Display usage information for Arabic Reading Helper."""
    parser = argparse.ArgumentParser(
        description="Arabic Reading Helper - Transform Arabic text into a learning experience",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Workflow:
---------
This tool uses Claude Code to process Arabic text. Follow these steps:

Step 1: Prepare your text
    python -m src.prepare input/mytext.txt

    This creates work/mytext_chunks.json with text ready for processing.

Step 2: Process with Claude Code
    Ask Claude Code to read the chunks file and process each chunk,
    providing the four layers (Arabic, pronunciation, romanization,
    translation) for each segment.

    Save the output to work/mytext_processed.json

Step 3: Build HTML output
    python -m src.build work/mytext_processed.json

    This generates output/mytext.html with the styled reader view.

Example:
--------
    # Prepare chunks from Arabic text file
    python -m src.prepare "input/Reverend Insanity 1 Arabic.txt"

    # [Process with Claude Code]

    # Build final HTML
    python -m src.build work/reverend_insanity_1_arabic_processed.json
""",
    )
    parser.add_argument(
        "command",
        nargs="?",
        choices=["prepare", "build", "help"],
        default="help",
        help="Command to run (prepare, build, or help)",
    )

    args = parser.parse_args()

    if args.command == "help" or args.command is None:
        parser.print_help()
    elif args.command == "prepare":
        print("Use: python -m src.prepare <input_file>")
        print("Run 'python -m src.prepare --help' for options.")
    elif args.command == "build":
        print("Use: python -m src.build <processed_json>")
        print("Run 'python -m src.build --help' for options.")

    sys.exit(0)


if __name__ == "__main__":
    main()
