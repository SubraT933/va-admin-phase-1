"""Gmail API v1 client."""
from .base_client import BaseAPIClient


class GmailClient(BaseAPIClient):
    """Read threads, send replies, label, archive, draft management."""

    def __init__(self, auth_token: str) -> None:
        super().__init__("https://gmail.googleapis.com/gmail/v1", auth_token)

    async def list_messages(self, user_id: str = "me", **kwargs) -> list:
        return await self.get(f"/users/{user_id}/messages", params=kwargs)

    async def get_message(self, msg_id: str, user_id: str = "me") -> dict:
        return await self.get(f"/users/{user_id}/messages/{msg_id}")

    async def send_message(self, message: dict, user_id: str = "me") -> dict:
        return await self.post(f"/users/{user_id}/messages/send", data=message)

    async def create_draft(self, draft: dict, user_id: str = "me") -> dict:
        return await self.post(f"/users/{user_id}/drafts", data=draft)
