"""Data structures and utilities for Arabic text processing.

This module provides data structures for processed text segments
and the prompt template for Claude Code to use when processing Arabic text.
"""

import json
from dataclasses import dataclass, asdict, field
from pathlib import Path


@dataclass
class Word:
    """Represents a single word with all four layers."""

    arabic: str
    pronunciation: str
    romanization: str
    translation: str

    def to_dict(self) -> dict:
        """Convert to dictionary."""
        return asdict(self)

    @classmethod
    def from_dict(cls, data: dict) -> "Word":
        """Create from dictionary."""
        return cls(
            arabic=data.get("arabic", ""),
            pronunciation=data.get("pronunciation", ""),
            romanization=data.get("romanization", ""),
            translation=data.get("translation", ""),
        )


@dataclass
class TextSegment:
    """Represents a processed text segment with word-level alignment."""

    words: list[Word] = field(default_factory=list)
    source_index: int = 0

    def to_dict(self) -> dict:
        """Convert to dictionary."""
        return {
            "words": [w.to_dict() for w in self.words],
            "source_index": self.source_index,
        }

    @classmethod
    def from_dict(cls, data: dict, index: int = 0) -> "TextSegment":
        """Create from dictionary."""
        words = [Word.from_dict(w) for w in data.get("words", [])]
        return cls(
            words=words,
            source_index=data.get("source_index", index),
        )


# Prompt template for Claude Code to use when processing Arabic text
PROCESSING_PROMPT = """You are an Arabic language expert. For the following Arabic text, provide a WORD-BY-WORD breakdown.

For each word in the text, provide:
1. The Arabic word (preserve all diacritics if present)
2. IPA pronunciation
3. Romanization (with macrons for long vowels)
4. English translation/meaning of that word

Format your response as JSON with this exact structure:
{
  "segments": [
    {
      "words": [
        {
          "arabic": "الكتاب",
          "pronunciation": "/al.ki.taːb/",
          "romanization": "al-kitāb",
          "translation": "the book"
        },
        {
          "arabic": "جميل",
          "pronunciation": "/dʒa.miːl/",
          "romanization": "jamīl",
          "translation": "beautiful"
        }
      ]
    }
  ]
}

Important:
- Process EACH WORD individually
- Keep words in their original order
- Split the text into segments of 5-12 words each, breaking at natural sentence or clause boundaries (punctuation like . ، ؛ ؟ !)
- Each segment should be one short sentence or clause — never a full paragraph
- Use proper IPA symbols for pronunciation
- Use standard Arabic romanization (ā, ī, ū for long vowels; ʿ for ʿayn; ʾ for hamza)
- For particles and prefixes attached to words (like ال, و, ب), you can include them with the word

Arabic text:
"""


def load_processed_segments(filepath: str | Path) -> list[TextSegment]:
    """Load processed segments from a JSON file.

    Args:
        filepath: Path to the JSON file containing processed segments.

    Returns:
        List of TextSegment objects.
    """
    path = Path(filepath)
    data = json.loads(path.read_text(encoding="utf-8"))

    segments = []
    for i, seg in enumerate(data.get("segments", [])):
        segments.append(TextSegment.from_dict(seg, i))

    return segments


def load_processed_data(filepath: str | Path) -> dict:
    """Load raw processed data from a JSON file.

    Args:
        filepath: Path to the JSON file.

    Returns:
        Raw dictionary data.
    """
    path = Path(filepath)
    return json.loads(path.read_text(encoding="utf-8"))


def save_processed_segments(segments: list[TextSegment], filepath: str | Path) -> None:
    """Save processed segments to a JSON file.

    Args:
        segments: List of TextSegment objects.
        filepath: Path to save the JSON file.
    """
    path = Path(filepath)
    path.parent.mkdir(parents=True, exist_ok=True)

    data = {
        "segments": [seg.to_dict() for seg in segments]
    }

    path.write_text(
        json.dumps(data, ensure_ascii=False, indent=2),
        encoding="utf-8"
    )
