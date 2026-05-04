"""Microsoft Graph API client for Outlook/Office 365."""
from .base_client import BaseAPIClient


class OutlookClient(BaseAPIClient):
    """Calendar events, emails, Teams meeting creation."""
    def __init__(self, auth_token: str) -> None:
        super().__init__("https://graph.microsoft.com/v1.0", auth_token)


"""Zoom REST API v2 client."""
class ZoomClient(BaseAPIClient):
    """Create/update/delete meetings, get join links."""
    def __init__(self, auth_token: str) -> None:
        super().__init__("https://api.zoom.us/v2", auth_token)


"""Slack Web API client."""
class SlackClient(BaseAPIClient):
    """Send notifications, task updates, escalation alerts."""
    def __init__(self, bot_token: str) -> None:
        super().__init__("https://slack.com/api", bot_token)


"""CRM client (Salesforce/HubSpot)."""
class CRMClient(BaseAPIClient):
    """Fetch deal data, contact info, pipeline status for briefings."""
    def __init__(self, base_url: str, auth_token: str) -> None:
        super().__init__(base_url, auth_token)
