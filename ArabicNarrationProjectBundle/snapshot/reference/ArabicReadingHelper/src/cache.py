"""Caching layer for API responses."""

import hashlib
import json
import os
from datetime import datetime
from pathlib import Path
from dataclasses import asdict

from .processor import TextSegment


class ProcessingCache:
    """Cache for storing and retrieving processed text results."""

    def __init__(self, cache_dir: str | None = None):
        """Initialize the cache.

        Args:
            cache_dir: Directory for cache files. Defaults to ../cache.
        """
        if cache_dir is None:
            cache_dir = os.getenv("CACHE_DIR")
            if cache_dir is None:
                cache_dir = Path(__file__).parent.parent / "cache"

        self.cache_dir = Path(cache_dir)
        self.cache_dir.mkdir(parents=True, exist_ok=True)
        self.enabled = os.getenv("CACHE_ENABLED", "true").lower() == "true"

    def get_cache_key(self, text: str) -> str:
        """Generate hash-based cache key for text.

        Args:
            text: The text to generate a key for.

        Returns:
            SHA-256 hash of the text.
        """
        return hashlib.sha256(text.encode("utf-8")).hexdigest()

    def _get_cache_path(self, text: str) -> Path:
        """Get the file path for a cached item.

        Args:
            text: The text to get cache path for.

        Returns:
            Path to the cache file.
        """
        key = self.get_cache_key(text)
        return self.cache_dir / f"{key}.json"

    def get(self, text: str) -> list[TextSegment] | None:
        """Retrieve cached result if exists.

        Args:
            text: The original Arabic text.

        Returns:
            List of TextSegment objects if cached, None otherwise.
        """
        if not self.enabled:
            return None

        cache_path = self._get_cache_path(text)

        if not cache_path.exists():
            return None

        try:
            with open(cache_path, "r", encoding="utf-8") as f:
                data = json.load(f)

            segments = []
            for seg_data in data.get("segments", []):
                segments.append(TextSegment(
                    arabic=seg_data["arabic"],
                    pronunciation=seg_data["pronunciation"],
                    romanization=seg_data["romanization"],
                    translation=seg_data["translation"],
                    source_index=seg_data.get("source_index", 0)
                ))

            return segments

        except (json.JSONDecodeError, KeyError, IOError):
            return None

    def set(self, text: str, segments: list[TextSegment]) -> None:
        """Store result in cache.

        Args:
            text: The original Arabic text.
            segments: List of processed TextSegment objects.
        """
        if not self.enabled:
            return

        cache_path = self._get_cache_path(text)

        data = {
            "text_hash": self.get_cache_key(text),
            "cached_at": datetime.now().isoformat(),
            "segments": [asdict(seg) for seg in segments]
        }

        with open(cache_path, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)

    def clear(self) -> int:
        """Clear all cached items.

        Returns:
            Number of items cleared.
        """
        count = 0
        for cache_file in self.cache_dir.glob("*.json"):
            cache_file.unlink()
            count += 1
        return count
