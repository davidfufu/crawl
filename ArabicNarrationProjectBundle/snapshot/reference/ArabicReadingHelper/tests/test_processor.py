"""Tests for the Arabic text processor data structures."""

import json
import tempfile
from pathlib import Path

import pytest

from src.processor import (
    TextSegment,
    PROCESSING_PROMPT,
    load_processed_segments,
    save_processed_segments,
)


class TestTextSegment:
    """Tests for TextSegment dataclass."""

    def test_text_segment_creation(self):
        """Test creating a TextSegment."""
        segment = TextSegment(
            arabic="السلام",
            pronunciation="/as.sa.laːm/",
            romanization="as-salām",
            translation="peace",
            source_index=0
        )
        assert segment.arabic == "السلام"
        assert segment.pronunciation == "/as.sa.laːm/"
        assert segment.romanization == "as-salām"
        assert segment.translation == "peace"

    def test_text_segment_to_dict(self):
        """Test converting TextSegment to dictionary."""
        segment = TextSegment(
            arabic="مرحبا",
            pronunciation="/mar.ħa.ba/",
            romanization="marḥabā",
            translation="hello",
            source_index=1
        )
        d = segment.to_dict()
        assert d["arabic"] == "مرحبا"
        assert d["translation"] == "hello"
        assert d["source_index"] == 1

    def test_text_segment_from_dict(self):
        """Test creating TextSegment from dictionary."""
        data = {
            "arabic": "شكرا",
            "pronunciation": "/ʃuk.ran/",
            "romanization": "shukran",
            "translation": "thank you"
        }
        segment = TextSegment.from_dict(data, index=2)
        assert segment.arabic == "شكرا"
        assert segment.translation == "thank you"
        assert segment.source_index == 2


class TestProcessingPrompt:
    """Tests for the processing prompt template."""

    def test_prompt_exists(self):
        """Test that PROCESSING_PROMPT is defined."""
        assert PROCESSING_PROMPT is not None
        assert len(PROCESSING_PROMPT) > 100

    def test_prompt_contains_instructions(self):
        """Test that prompt contains key instructions."""
        assert "Arabic" in PROCESSING_PROMPT
        assert "pronunciation" in PROCESSING_PROMPT.lower()
        assert "romanization" in PROCESSING_PROMPT.lower()
        assert "translation" in PROCESSING_PROMPT.lower()
        assert "JSON" in PROCESSING_PROMPT


class TestSegmentIO:
    """Tests for saving and loading segments."""

    def test_save_and_load_segments(self):
        """Test round-trip save and load of segments."""
        segments = [
            TextSegment(
                arabic="السلام عليكم",
                pronunciation="/as.sa.laː.mu ʕa.laj.kum/",
                romanization="as-salāmu ʿalaykum",
                translation="peace be upon you",
                source_index=0
            ),
            TextSegment(
                arabic="مرحبا",
                pronunciation="/mar.ħa.ba/",
                romanization="marḥabā",
                translation="hello",
                source_index=1
            ),
        ]

        with tempfile.TemporaryDirectory() as tmpdir:
            filepath = Path(tmpdir) / "test_segments.json"
            save_processed_segments(segments, filepath)

            # Verify file exists and has content
            assert filepath.exists()
            data = json.loads(filepath.read_text())
            assert "segments" in data
            assert len(data["segments"]) == 2

            # Load and verify
            loaded = load_processed_segments(filepath)
            assert len(loaded) == 2
            assert loaded[0].arabic == "السلام عليكم"
            assert loaded[1].translation == "hello"
