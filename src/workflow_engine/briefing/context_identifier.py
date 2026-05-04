"""
Briefing Sub-Modules — Sprint 4A
────────────────────────────────
Each file implements one stage of the briefing pipeline.

Owner: Backend Engineers
Phase: 4A (Weeks 8-9)
"""

# ── context_identifier.py ──
# Identifies: who, what meeting, topic, urgency level

from dataclasses import dataclass
from enum import Enum


class UrgencyLevel(Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"


class BriefingType(Enum):
    PRE_MEETING = "pre_meeting"     # Agenda, attendee context
    DAILY_REPORT = "daily_report"   # KPIs, metrics, overnight updates
    AD_HOC = "ad_hoc"               # Manual CEO request


@dataclass
class BriefingContext:
    """Extracted context for briefing generation."""
    briefing_type: BriefingType
    meeting_id: str | None = None
    topic: str | None = None
    urgency: UrgencyLevel = UrgencyLevel.MEDIUM
    attendees: list[str] | None = None
    requested_by: str = "schedule"


class ContextIdentifier:
    """Parses trigger data to identify briefing context."""

    async def identify(self, trigger_data: dict) -> BriefingContext:
        """Extract who, what meeting, topic, urgency from trigger."""
        # TODO: Use AI engine to parse natural language if manual trigger
        # TODO: Pull meeting data from calendar if pre-meeting trigger
        return BriefingContext(briefing_type=BriefingType.DAILY_REPORT)
