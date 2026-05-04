"""Delivery engine — delivers via Email, Slack, or Dashboard push."""

from enum import Enum


class DeliveryChannel(Enum):
    EMAIL = "email"
    SLACK = "slack"
    DASHBOARD = "dashboard"


class DeliveryEngine:
    """Delivers completed briefings to the CEO via preferred channel."""

    async def deliver(self, content: bytes | dict, channel: DeliveryChannel) -> bool:
        """Send briefing via specified channel. Returns success status."""
        # TODO: Route to Gmail connector, Slack connector, or frontend push
        return False
