"""Text parsing and segmentation for Arabic text."""

import re
from pathlib import Path


class ArabicTextParser:
    """Parser for loading and segmenting Arabic text."""

    # Arabic sentence-ending punctuation
    SENTENCE_ENDINGS = r'[.!?؟،؛\n]'

    def load_file(self, filepath: str) -> str:
        """Load UTF-8 text file and return content.

        Args:
            filepath: Path to the text file.

        Returns:
            The text content with BOM removed if present.
        """
        path = Path(filepath)
        content = path.read_text(encoding="utf-8-sig")  # Handles BOM
        return content.strip()

    def segment_sentences(self, text: str) -> list[str]:
        """Split text into sentences using Arabic punctuation.

        Arabic sentence endings include:
        - . (period)
        - ؟ (Arabic question mark)
        - ! (exclamation mark)
        - ، (Arabic comma - for clause separation)
        - ؛ (Arabic semicolon)

        Args:
            text: Arabic text to segment.

        Returns:
            List of sentence strings.
        """
        # Split on sentence endings but keep the delimiter
        parts = re.split(f'({self.SENTENCE_ENDINGS})', text)

        sentences = []
        current = ""

        for part in parts:
            if re.match(self.SENTENCE_ENDINGS, part):
                current += part
                if current.strip():
                    sentences.append(current.strip())
                current = ""
            else:
                current += part

        # Add any remaining text
        if current.strip():
            sentences.append(current.strip())

        return sentences

    def segment_paragraphs(self, text: str) -> list[str]:
        """Split text by paragraph breaks.

        Args:
            text: Text to segment.

        Returns:
            List of paragraph strings.
        """
        paragraphs = re.split(r'\n\s*\n', text)
        return [p.strip() for p in paragraphs if p.strip()]

    def create_chunks(self, text: str, max_chars: int = 500) -> list[str]:
        """Create chunks for API processing, respecting sentence boundaries.

        Args:
            text: Text to chunk.
            max_chars: Maximum characters per chunk.

        Returns:
            List of text chunks.
        """
        sentences = self.segment_sentences(text)
        chunks = []
        current_chunk = ""

        for sentence in sentences:
            # If single sentence exceeds max, it becomes its own chunk
            if len(sentence) > max_chars:
                if current_chunk:
                    chunks.append(current_chunk.strip())
                    current_chunk = ""
                chunks.append(sentence)
                continue

            # Check if adding this sentence exceeds limit
            if len(current_chunk) + len(sentence) + 1 > max_chars:
                if current_chunk:
                    chunks.append(current_chunk.strip())
                current_chunk = sentence
            else:
                if current_chunk:
                    current_chunk += " " + sentence
                else:
                    current_chunk = sentence

        # Add final chunk
        if current_chunk:
            chunks.append(current_chunk.strip())

        return chunks
