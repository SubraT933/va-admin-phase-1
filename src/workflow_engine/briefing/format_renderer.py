"""Format renderer — generates PDF/Doc, Slides, or Dashboard output."""

from enum import Enum


class OutputFormat(Enum):
    PDF = "pdf"
    SLIDES = "slides"
    DASHBOARD = "dashboard"


class FormatRenderer:
    """Renders briefing into the CEO's preferred output format."""

    async def render(self, summary: str, insights: dict, fmt: OutputFormat) -> bytes | dict:
        """Render briefing into specified format."""
        # TODO: PDF generation via reportlab or weasyprint
        # TODO: Slides via python-pptx
        # TODO: Dashboard returns structured JSON for frontend
        return b""
