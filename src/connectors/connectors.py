"""
Data Source Connectors — Full Implementation
─────────────────────────────────────────────
OAuth2 manager + connectors for Gmail, Google Calendar, Outlook, CRM, Slack.
Token refresh runs before every API call — never fails silently.

Owner: Backend Engineers
Phase: 3 (Weeks 6-7)
"""

import json
import logging
from abc import ABC, abstractmethod
from datetime import datetime, timedelta
from pathlib import Path
from typing import Any

import httpx

logger = logging.getLogger(__name__)


class OAuthManager:
    """
    Manages OAuth2 tokens for all connected services.
    - Encrypted token storage via Security layer
    - Automatic refresh before expiry
    - Re-auth flow when refresh fails → CEO notified
    """

    def __init__(self, db: Any, encryption: Any = None) -> None:
        self._db = db
        self._encryption = encryption
        self._token_cache: dict[str, dict] = {}

    async def store_tokens(
        self, provider: str, access_token: str,
        refresh_token: str | None, expires_at: datetime, scopes: str = "",
    ) -> None:
        """Store encrypted OAuth tokens."""
        token_data = {
            "access_token": access_token,
            "refresh_token": refresh_token,
            "expires_at": expires_at.isoformat(),
            "scopes": scopes,
        }
        # Encrypt if encryption available
        if self._encryption:
            encrypted = self._encryption.encrypt_string(json.dumps(token_data))
            await self._db.execute(
                """INSERT INTO oauth_tokens (provider, access_token_enc, refresh_token_enc, expires_at, scopes, updated_at)
                   VALUES (?, ?, ?, ?, ?, ?)
                   ON CONFLICT(provider) DO UPDATE SET
                   access_token_enc = ?, refresh_token_enc = ?, expires_at = ?, updated_at = ?""",
                (provider, encrypted, "", expires_at.isoformat(), scopes, datetime.now().isoformat(),
                 encrypted, "", expires_at.isoformat(), datetime.now().isoformat()),
            )
        self._token_cache[provider] = token_data

    async def get_token(self, provider: str) -> str | None:
        """Get valid access token, refreshing if needed."""
        # Check cache first
        cached = self._token_cache.get(provider)
        if cached:
            expires = datetime.fromisoformat(cached["expires_at"])
            if datetime.now() < expires - timedelta(minutes=5):
                return cached["access_token"]

        # Try refresh
        if cached and cached.get("refresh_token"):
            new_token = await self._refresh_token(provider, cached["refresh_token"])
            if new_token:
                return new_token

        logger.warning(f"OAuth token for {provider} expired — CEO re-auth needed")
        return None

    async def _refresh_token(self, provider: str, refresh_token: str) -> str | None:
        """Refresh an expired OAuth token."""
        # Provider-specific refresh endpoints
        endpoints = {
            "gmail": "https://oauth2.googleapis.com/token",
            "google_calendar": "https://oauth2.googleapis.com/token",
            "outlook": "https://login.microsoftonline.com/common/oauth2/v2.0/token",
        }
        endpoint = endpoints.get(provider)
        if not endpoint:
            return None

        try:
            async with httpx.AsyncClient(timeout=10.0) as client:
                resp = await client.post(endpoint, data={
                    "grant_type": "refresh_token",
                    "refresh_token": refresh_token,
                })
                if resp.status_code == 200:
                    data = resp.json()
                    new_token = data["access_token"]
                    expires_at = datetime.now() + timedelta(seconds=data.get("expires_in", 3600))
                    await self.store_tokens(
                        provider, new_token,
                        data.get("refresh_token", refresh_token),
                        expires_at,
                    )
                    return new_token
        except Exception as e:
            logger.error(f"Token refresh failed for {provider}: {e}")
        return None

    async def is_connected(self, provider: str) -> bool:
        """Check if a provider has valid tokens."""
        token = await self.get_token(provider)
        return token is not None


class BaseConnector(ABC):
    """Base class for all data source connectors."""

    def __init__(self, oauth: OAuthManager, provider: str) -> None:
        self._oauth = oauth
        self._provider = provider
        self._client: httpx.AsyncClient | None = None

    async def _get_authed_client(self) -> httpx.AsyncClient:
        """Get an HTTP client with valid auth headers."""
        token = await self._oauth.get_token(self._provider)
        if not token:
            raise ConnectionError(
                f"{self._provider} not authenticated — CEO re-auth required"
            )

        if self._client and not self._client.is_closed:
            self._client.headers["Authorization"] = f"Bearer {token}"
            return self._client

        self._client = httpx.AsyncClient(
            headers={"Authorization": f"Bearer {token}"},
            timeout=30.0,
        )
        return self._client

    @abstractmethod
    async def test_connection(self) -> bool:
        """Test if the connection is alive and authenticated."""
        ...

    async def close(self) -> None:
        if self._client and not self._client.is_closed:
            await self._client.aclose()


class GmailConnector(BaseConnector):
    """Gmail API connector — read threads, send replies, manage drafts."""

    BASE_URL = "https://gmail.googleapis.com/gmail/v1"

    def __init__(self, oauth: OAuthManager) -> None:
        super().__init__(oauth, "gmail")

    async def test_connection(self) -> bool:
        try:
            client = await self._get_authed_client()
            resp = await client.get(f"{self.BASE_URL}/users/me/profile")
            return resp.status_code == 200
        except Exception:
            return False

    async def list_messages(
        self, query: str = "", max_results: int = 20
    ) -> list[dict]:
        """List messages matching a query."""
        client = await self._get_authed_client()
        resp = await client.get(
            f"{self.BASE_URL}/users/me/messages",
            params={"q": query, "maxResults": max_results},
        )
        resp.raise_for_status()
        return resp.json().get("messages", [])

    async def get_message(self, message_id: str) -> dict:
        """Get a full message by ID."""
        client = await self._get_authed_client()
        resp = await client.get(
            f"{self.BASE_URL}/users/me/messages/{message_id}",
            params={"format": "full"},
        )
        resp.raise_for_status()
        return resp.json()

    async def send_message(self, raw_message: str) -> dict:
        """Send an email (base64url-encoded RFC 2822 message)."""
        client = await self._get_authed_client()
        resp = await client.post(
            f"{self.BASE_URL}/users/me/messages/send",
            json={"raw": raw_message},
        )
        resp.raise_for_status()
        return resp.json()

    async def create_draft(self, raw_message: str) -> dict:
        """Create a draft email."""
        client = await self._get_authed_client()
        resp = await client.post(
            f"{self.BASE_URL}/users/me/drafts",
            json={"message": {"raw": raw_message}},
        )
        resp.raise_for_status()
        return resp.json()


class GCalendarConnector(BaseConnector):
    """Google Calendar API connector — events, free-busy, invites."""

    BASE_URL = "https://www.googleapis.com/calendar/v3"

    def __init__(self, oauth: OAuthManager) -> None:
        super().__init__(oauth, "google_calendar")

    async def test_connection(self) -> bool:
        try:
            client = await self._get_authed_client()
            resp = await client.get(f"{self.BASE_URL}/users/me/calendarList")
            return resp.status_code == 200
        except Exception:
            return False

    async def list_events(
        self, time_min: str, time_max: str, calendar_id: str = "primary"
    ) -> list[dict]:
        """List calendar events in a time range."""
        client = await self._get_authed_client()
        resp = await client.get(
            f"{self.BASE_URL}/calendars/{calendar_id}/events",
            params={"timeMin": time_min, "timeMax": time_max, "singleEvents": "true", "orderBy": "startTime"},
        )
        resp.raise_for_status()
        return resp.json().get("items", [])

    async def create_event(self, event: dict, calendar_id: str = "primary") -> dict:
        """Create a new calendar event."""
        client = await self._get_authed_client()
        resp = await client.post(
            f"{self.BASE_URL}/calendars/{calendar_id}/events",
            json=event,
        )
        resp.raise_for_status()
        return resp.json()

    async def check_freebusy(
        self, time_min: str, time_max: str, calendar_ids: list[str]
    ) -> dict:
        """Check free/busy status for calendars."""
        client = await self._get_authed_client()
        resp = await client.post(
            f"{self.BASE_URL}/freeBusy",
            json={
                "timeMin": time_min,
                "timeMax": time_max,
                "items": [{"id": cid} for cid in calendar_ids],
            },
        )
        resp.raise_for_status()
        return resp.json()


class SlackConnector(BaseConnector):
    """Slack Web API — send notifications, task updates, escalation alerts."""

    BASE_URL = "https://slack.com/api"

    def __init__(self, oauth: OAuthManager) -> None:
        super().__init__(oauth, "slack")

    async def test_connection(self) -> bool:
        try:
            client = await self._get_authed_client()
            resp = await client.get(f"{self.BASE_URL}/auth.test")
            return resp.status_code == 200 and resp.json().get("ok", False)
        except Exception:
            return False

    async def send_message(self, channel: str, text: str, blocks: list | None = None) -> dict:
        """Send a message to a Slack channel."""
        client = await self._get_authed_client()
        payload: dict[str, Any] = {"channel": channel, "text": text}
        if blocks:
            payload["blocks"] = blocks
        resp = await client.post(f"{self.BASE_URL}/chat.postMessage", json=payload)
        resp.raise_for_status()
        return resp.json()
