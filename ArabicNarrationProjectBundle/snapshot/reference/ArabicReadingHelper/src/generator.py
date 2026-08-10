"""HTML output generation for Arabic Reading Helper."""

from pathlib import Path

import jinja2

from .processor import TextSegment


class HTMLGenerator:
    """Generator for creating styled HTML output from processed text."""

    def __init__(self, template_dir: str | None = None):
        """Initialize the generator with template directory.

        Args:
            template_dir: Path to templates directory. Defaults to ../templates.
        """
        if template_dir is None:
            template_dir = Path(__file__).parent.parent / "templates"
        else:
            template_dir = Path(template_dir)

        self.template_dir = template_dir
        self.env = jinja2.Environment(
            loader=jinja2.FileSystemLoader(str(template_dir)),
            autoescape=jinja2.select_autoescape(["html", "xml"])
        )

    def generate_reader(self, segments: list[TextSegment], title: str) -> str:
        """Generate complete HTML reader page.

        Args:
            segments: List of processed text segments with word-level data.
            title: Title for the HTML page.

        Returns:
            Complete HTML string.
        """
        template = self.env.get_template("reader.html")

        # Convert dataclass objects to dicts for template
        segment_dicts = [seg.to_dict() for seg in segments]

        return template.render(
            title=title,
            segments=segment_dicts
        )

    def generate_reader_from_dicts(
        self,
        segments: list[dict],
        title: str,
        chapter_num: int | None = None,
        total_chapters: int | None = None,
        prev_chapter: int | None = None,
        next_chapter: int | None = None,
        chapter_list: list[dict] | None = None
    ) -> str:
        """Generate complete HTML reader page from raw dictionaries.

        Args:
            segments: List of segment dictionaries with word-level data.
            title: Title for the HTML page.
            chapter_num: Current chapter number (optional).
            total_chapters: Total number of chapters (optional).
            prev_chapter: Previous chapter number (optional).
            next_chapter: Next chapter number (optional).
            chapter_list: List of chapter info dicts with 'num' and 'title' keys (optional).

        Returns:
            Complete HTML string.
        """
        template = self.env.get_template("reader.html")

        return template.render(
            title=title,
            segments=segments,
            chapter_num=chapter_num,
            total_chapters=total_chapters,
            prev_chapter=prev_chapter,
            next_chapter=next_chapter,
            chapter_list=chapter_list
        )
