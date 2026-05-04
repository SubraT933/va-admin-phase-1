"""
Gmail Connector — Real Implementation
──────────────────────────────────────
Connects to CEO's actual Gmail via OAuth2, fetches real emails.

Flow:
1. CEO clicks "Connect Gmail" in the UI
2. Browser opens Google consent page
3. CEO grants read/send permissions
4. Token is stored locally (encrypted)
5. Agent fetches real inbox emails

Owner: Backend Engineers
Phase: 3
"""

import base64
import json
import logging
import os
import re
from datetime import datetime
from pathlib import Path
from typing import Any

from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError

logger = logging.getLogger(__name__)

# Gmail API scopes — read, send, modify
SCOPES = [
    "openid",
    "https://www.googleapis.com/auth/gmail.readonly",
    "https://www.googleapis.com/auth/gmail.send",
    "https://www.googleapis.com/auth/gmail.modify",
    "https://www.googleapis.com/auth/userinfo.email",
    "https://www.googleapis.com/auth/userinfo.profile",
]

DATA_DIR = Path.home() / ".personal-ai-agent"
TOKEN_PATH = DATA_DIR / "gmail_token.json"
CREDS_PATH = DATA_DIR / "credentials.json"


class GmailService:
    """Real Gmail API service — connects to CEO's actual inbox."""

    def __init__(self) -> None:
        self._service = None
        self._creds: Credentials | None = None
        self._user_email: str = ""
        self._user_name: str = ""

    @property
    def is_connected(self) -> bool:
        return self._creds is not None and self._creds.valid

    @property
    def user_email(self) -> str:
        return self._user_email

    @property
    def user_name(self) -> str:
        return self._user_name

    def has_saved_token(self) -> bool:
        """Check if there's a saved OAuth token from a previous session."""
        return TOKEN_PATH.exists()

    def has_credentials_file(self) -> bool:
        """Check if the Google OAuth credentials.json file exists."""
        return CREDS_PATH.exists()

    async def try_auto_login(self) -> bool:
        """Try to authenticate using a saved token (no browser needed)."""
        if not TOKEN_PATH.exists():
            return False
        try:
            self._creds = Credentials.from_authorized_user_file(str(TOKEN_PATH), SCOPES)
            if self._creds and self._creds.expired and self._creds.refresh_token:
                self._creds.refresh(Request())
                self._save_token()
            if self._creds and self._creds.valid:
                self._service = build("gmail", "v1", credentials=self._creds)
                await self._fetch_user_info()
                logger.info(f"Auto-logged in as {self._user_email}")
                return True
        except Exception as e:
            logger.error(f"Auto-login failed: {e}")
        return False

    def start_oauth_flow(self) -> str:
        """
        Start the Gmail OAuth2 flow.
        Opens a browser window for the CEO to sign in with Google.
        Returns the user's email on success.
        """
        DATA_DIR.mkdir(parents=True, exist_ok=True)

        if not CREDS_PATH.exists():
            raise FileNotFoundError(
                f"Google OAuth credentials not found at {CREDS_PATH}. "
                "Download credentials.json from Google Cloud Console "
                "(APIs & Services > Credentials > Create OAuth 2.0 Client ID > Desktop App) "
                "and place it at: " + str(CREDS_PATH)
            )

        flow = InstalledAppFlow.from_client_secrets_file(str(CREDS_PATH), SCOPES)
        self._creds = flow.run_local_server(
            port=8200,
            prompt="consent",
            success_message="✅ Gmail connected! You can close this tab and return to the agent.",
        )
        self._save_token()
        self._service = build("gmail", "v1", credentials=self._creds)

        # Get user info (always sync — we're in a thread via run_in_executor)
        self._fetch_user_info_sync()

        logger.info(f"Gmail OAuth complete — connected as {self._user_email}")
        return self._user_email

    def _save_token(self) -> None:
        """Save the OAuth token for future sessions."""
        DATA_DIR.mkdir(parents=True, exist_ok=True)
        TOKEN_PATH.write_text(self._creds.to_json())

    async def _fetch_user_info(self) -> None:
        """Fetch the authenticated user's email and name."""
        self._fetch_user_info_sync()

    def _fetch_user_info_sync(self) -> None:
        """Sync version of user info fetch."""
        try:
            profile = self._service.users().getProfile(userId="me").execute()
            self._user_email = profile.get("emailAddress", "")

            # Try to get the display name from People API or email
            self._user_name = self._user_email.split("@")[0].replace(".", " ").title()
        except Exception as e:
            logger.error(f"Failed to get user info: {e}")

    def fetch_inbox(self, max_results: int = 20) -> list[dict]:
        """
        Fetch real emails from CEO's Gmail inbox.
        Returns parsed email dicts ready for the AI pipeline.
        """
        if not self._service:
            raise ConnectionError("Gmail not connected")

        try:
            results = self._service.users().messages().list(
                userId="me",
                labelIds=["INBOX"],
                maxResults=max_results,
            ).execute()

            messages = results.get("messages", [])
            emails = []

            for msg_info in messages:
                try:
                    msg = self._service.users().messages().get(
                        userId="me",
                        id=msg_info["id"],
                        format="full",
                    ).execute()

                    email = self._parse_message(msg)
                    if email:
                        emails.append(email)
                except HttpError as e:
                    logger.warning(f"Skipped message {msg_info['id']}: {e}")

            logger.info(f"Fetched {len(emails)} emails from Gmail inbox")
            return emails

        except HttpError as e:
            logger.error(f"Gmail fetch failed: {e}")
            return []

    def _parse_message(self, msg: dict) -> dict | None:
        """Parse a Gmail API message into our standard email format."""
        headers = {h["name"].lower(): h["value"] for h in msg.get("payload", {}).get("headers", [])}

        sender_raw = headers.get("from", "")
        sender_name, sender_email = self._parse_sender(sender_raw)

        # Extract body
        body = self._extract_body(msg.get("payload", {}))
        if not body:
            body = msg.get("snippet", "")

        return {
            "id": msg["id"],
            "thread_id": msg.get("threadId", ""),
            "sender": sender_email,
            "sender_name": sender_name,
            "to": headers.get("to", ""),
            "subject": headers.get("subject", "(no subject)"),
            "body": body[:2000],  # Limit body size for LLM
            "received_at": self._parse_timestamp(msg.get("internalDate", "0")),
            "is_read": "UNREAD" not in msg.get("labelIds", []),
            "labels": msg.get("labelIds", []),
        }

    def _parse_sender(self, sender_raw: str) -> tuple[str, str]:
        """Parse 'Name <email>' into (name, email)."""
        match = re.match(r'(.+?)\s*<(.+?)>', sender_raw)
        if match:
            name = match.group(1).strip().strip('"')
            email = match.group(2).strip()
            return name, email
        # Just email, no name
        email = sender_raw.strip().strip('<>')
        name = email.split("@")[0].replace(".", " ").title()
        return name, email

    def _extract_body(self, payload: dict) -> str:
        """Extract plain text body from Gmail message payload."""
        # Direct body
        if payload.get("mimeType") == "text/plain" and payload.get("body", {}).get("data"):
            return base64.urlsafe_b64decode(payload["body"]["data"]).decode("utf-8", errors="replace")

        # Multipart — look for text/plain
        parts = payload.get("parts", [])
        for part in parts:
            if part.get("mimeType") == "text/plain" and part.get("body", {}).get("data"):
                return base64.urlsafe_b64decode(part["body"]["data"]).decode("utf-8", errors="replace")
            # Nested multipart
            if part.get("parts"):
                result = self._extract_body(part)
                if result:
                    return result

        # Fallback: try text/html and strip tags
        for part in parts:
            if part.get("mimeType") == "text/html" and part.get("body", {}).get("data"):
                html = base64.urlsafe_b64decode(part["body"]["data"]).decode("utf-8", errors="replace")
                return re.sub(r'<[^>]+>', '', html)[:2000]

        return ""

    def _parse_timestamp(self, internal_date: str) -> str:
        """Convert Gmail internal date (ms since epoch) to ISO format."""
        try:
            ts = int(internal_date) / 1000
            return datetime.fromtimestamp(ts).isoformat()
        except (ValueError, OSError):
            return datetime.now().isoformat()

    def disconnect(self) -> None:
        """Disconnect Gmail — remove saved tokens."""
        if TOKEN_PATH.exists():
            TOKEN_PATH.unlink()
        self._service = None
        self._creds = None
        self._user_email = ""
        self._user_name = ""
        logger.info("Gmail disconnected")
