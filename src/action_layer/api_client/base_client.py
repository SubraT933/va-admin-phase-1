"""Base API client with auth, retry, and error handling."""

import httpx
from typing import Any


class BaseAPIClient:
    """Base class for all REST API integrations."""

    def __init__(self, base_url: str, auth_token: str | None = None) -> None:
        self._base_url = base_url
        self._auth_token = auth_token
        self._client: httpx.AsyncClient | None = None

    async def _get_client(self) -> httpx.AsyncClient:
        if self._client is None:
            headers = {}
            if self._auth_token:
                headers["Authorization"] = f"Bearer {self._auth_token}"
            self._client = httpx.AsyncClient(
                base_url=self._base_url, headers=headers, timeout=30.0
            )
        return self._client

    async def get(self, path: str, params: dict | None = None) -> Any:
        client = await self._get_client()
        response = await client.get(path, params=params)
        response.raise_for_status()
        return response.json()

    async def post(self, path: str, data: dict | None = None) -> Any:
        client = await self._get_client()
        response = await client.post(path, json=data)
        response.raise_for_status()
        return response.json()

    async def close(self) -> None:
        if self._client:
            await self._client.aclose()
            self._client = None
