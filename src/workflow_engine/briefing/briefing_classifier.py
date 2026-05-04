"""Briefing classifier, data fetcher, filter, analysis, and output modules."""

# ── briefing_classifier.py ──
# Classifies: Pre-meeting (agenda) | Daily report (KPI) | Ad-hoc
# Uses context from context_identifier to route to correct data sources


class BriefingClassifier:
    """Routes briefing to correct data pipeline based on type."""

    async def classify(self, context: dict) -> str:
        """Returns briefing type string for routing."""
        # TODO: Implement classification logic
        return "daily_report"
