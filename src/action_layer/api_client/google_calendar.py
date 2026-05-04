"""Google Calendar API v3 client."""
from .base_client import BaseAPIClient


class GoogleCalendarClient(BaseAPIClient):
    """Create/edit/cancel events, check free-busy, send invites, generate Meet links."""

    def __init__(self, auth_token: str) -> None:
        super().__init__("https://www.googleapis.com/calendar/v3", auth_token)

    async def list_events(self, calendar_id: str = "primary", **kwargs) -> list:
        return await self.get(f"/calendars/{calendar_id}/events", params=kwargs)

    async def create_event(self, event: dict, calendar_id: str = "primary") -> dict:
        return await self.post(f"/calendars/{calendar_id}/events", data=event)

    async def check_freebusy(self, time_min: str, time_max: str, items: list) -> dict:
        return await self.post("/freeBusy", data={
            "timeMin": time_min, "timeMax": time_max, "items": items
        })
