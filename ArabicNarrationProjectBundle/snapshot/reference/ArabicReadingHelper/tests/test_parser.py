"""Tests for the Arabic text parser."""

import pytest
from src.parser import ArabicTextParser


class TestArabicTextParser:
    """Tests for ArabicTextParser class."""

    def setup_method(self):
        """Set up test fixtures."""
        self.parser = ArabicTextParser()

    def test_segment_sentences_arabic_punctuation(self):
        """Test segmentation with Arabic punctuation."""
        text = "السلام عليكم. كيف حالك؟ أنا بخير!"
        sentences = self.parser.segment_sentences(text)
        assert len(sentences) == 3
        assert "السلام عليكم." in sentences[0]

    def test_segment_sentences_arabic_comma(self):
        """Test segmentation with Arabic comma."""
        text = "مرحبا، أهلا وسهلا"
        sentences = self.parser.segment_sentences(text)
        assert len(sentences) >= 1

    def test_segment_paragraphs(self):
        """Test paragraph segmentation."""
        text = "الفقرة الأولى.\n\nالفقرة الثانية."
        paragraphs = self.parser.segment_paragraphs(text)
        assert len(paragraphs) == 2

    def test_create_chunks_respects_limit(self):
        """Test that chunks respect character limit."""
        text = "السلام عليكم. " * 50  # Long text
        chunks = self.parser.create_chunks(text, max_chars=100)
        for chunk in chunks:
            # Allow some overflow for sentence boundaries
            assert len(chunk) <= 150

    def test_create_chunks_single_sentence(self):
        """Test chunking with single short sentence."""
        text = "السلام عليكم."
        chunks = self.parser.create_chunks(text)
        assert len(chunks) == 1
        assert chunks[0] == text

    def test_empty_text(self):
        """Test handling of empty text."""
        sentences = self.parser.segment_sentences("")
        assert sentences == []

    def test_preserve_diacritics(self):
        """Test that diacritics are preserved."""
        text = "السَّلَامُ عَلَيْكُمْ"
        sentences = self.parser.segment_sentences(text + ".")
        assert "السَّلَامُ" in sentences[0]
