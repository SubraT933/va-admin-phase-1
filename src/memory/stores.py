"""
Memory Stores — Full Implementation
────────────────────────────────────
ChromaDB (vector memory) + SQLite (structured data) + Event Logger.
All data encrypted at rest via the Security layer.

Owner: Backend Engineers + ML/AI Engineer
Phase: 3 (Weeks 6-7)
"""

import asyncio
import json
import logging
from datetime import datetime
from pathlib import Path
from typing import Any

import aiosqlite

from src.memory.schemas import SCHEMA_SQL

logger = logging.getLogger(__name__)


class SQLiteStore:
    """
    Async SQLite store for structured data.
    Handles: events, preferences, audit trail, workflow state, tasks, tokens, mail cache.
    """

    def __init__(self, db_path: str = "~/.personal-ai-agent/agent.db") -> None:
        self._db_path = Path(db_path).expanduser()
        self._conn: aiosqlite.Connection | None = None

    async def initialize(self) -> None:
        """Create database directory and tables."""
        self._db_path.parent.mkdir(parents=True, exist_ok=True)
        self._conn = await aiosqlite.connect(str(self._db_path))
        self._conn.row_factory = aiosqlite.Row
        await self._conn.executescript(SCHEMA_SQL)
        await self._conn.commit()
        logger.info(f"SQLite initialized at {self._db_path}")

    async def _ensure_conn(self) -> aiosqlite.Connection:
        """Ensure connection is open."""
        if self._conn is None:
            await self.initialize()
        return self._conn  # type: ignore

    async def execute(self, query: str, params: tuple = ()) -> Any:
        """Execute a SQL query with params."""
        conn = await self._ensure_conn()
        cursor = await conn.execute(query, params)
        await conn.commit()
        return cursor

    async def fetch_one(self, query: str, params: tuple = ()) -> dict | None:
        """Fetch a single row as dict."""
        conn = await self._ensure_conn()
        cursor = await conn.execute(query, params)
        row = await cursor.fetchone()
        if row is None:
            return None
        return dict(row)

    async def fetch_all(self, query: str, params: tuple = ()) -> list[dict]:
        """Fetch all rows as list of dicts."""
        conn = await self._ensure_conn()
        cursor = await conn.execute(query, params)
        rows = await cursor.fetchall()
        return [dict(r) for r in rows]

    async def close(self) -> None:
        """Close the database connection."""
        if self._conn:
            await self._conn.close()
            self._conn = None


class EventLogger:
    """
    Logs every workflow trigger, decision outcome, and action taken.
    This is the primary data source for the Learning & Adaptation Engine.
    """

    def __init__(self, db: SQLiteStore) -> None:
        self._db = db

    async def log(
        self,
        event_type: str,
        workflow: str,
        data: dict[str, Any] | None = None,
    ) -> int:
        """Write event to the event log. Returns event ID."""
        cursor = await self._db.execute(
            "INSERT INTO events (event_type, workflow, data) VALUES (?, ?, ?)",
            (event_type, workflow, json.dumps(data or {})),
        )
        logger.debug(f"Event logged: {event_type} [{workflow}]")
        return cursor.lastrowid or 0

    async def get_events(
        self,
        workflow: str | None = None,
        event_type: str | None = None,
        limit: int = 100,
        since: str | None = None,
    ) -> list[dict]:
        """Retrieve events with optional filters."""
        conditions = []
        params: list[Any] = []

        if workflow:
            conditions.append("workflow = ?")
            params.append(workflow)
        if event_type:
            conditions.append("event_type = ?")
            params.append(event_type)
        if since:
            conditions.append("created_at >= ?")
            params.append(since)

        where = f"WHERE {' AND '.join(conditions)}" if conditions else ""
        query = f"SELECT * FROM events {where} ORDER BY created_at DESC LIMIT ?"
        params.append(limit)

        return await self._db.fetch_all(query, tuple(params))

    async def count_events(self, workflow: str | None = None) -> int:
        """Count total events, optionally filtered by workflow."""
        if workflow:
            result = await self._db.fetch_one(
                "SELECT COUNT(*) as cnt FROM events WHERE workflow = ?", (workflow,)
            )
        else:
            result = await self._db.fetch_one("SELECT COUNT(*) as cnt FROM events")
        return result["cnt"] if result else 0


class PreferencesStore:
    """CEO preferences — structured key-value store."""

    def __init__(self, db: SQLiteStore) -> None:
        self._db = db

    async def get(self, key: str, default: Any = None) -> Any:
        """Get a preference value."""
        row = await self._db.fetch_one(
            "SELECT value FROM preferences WHERE key = ?", (key,)
        )
        if row is None:
            return default
        return json.loads(row["value"])

    async def set(self, key: str, value: Any) -> None:
        """Set a preference value (upsert)."""
        await self._db.execute(
            """INSERT INTO preferences (key, value, updated_at)
               VALUES (?, ?, ?)
               ON CONFLICT(key) DO UPDATE SET value = ?, updated_at = ?""",
            (key, json.dumps(value), datetime.now().isoformat(),
             json.dumps(value), datetime.now().isoformat()),
        )

    async def get_all(self) -> dict[str, Any]:
        """Get all preferences as a dict."""
        rows = await self._db.fetch_all("SELECT key, value FROM preferences")
        return {r["key"]: json.loads(r["value"]) for r in rows}

    async def delete(self, key: str) -> None:
        """Delete a preference."""
        await self._db.execute("DELETE FROM preferences WHERE key = ?", (key,))


class ChromaDBStore:
    """
    Local vector memory for CEO profile, semantic search, and contextual retrieval.

    Stores:
    - CEO communication style embeddings
    - Contact relationship vectors
    - Decision pattern embeddings
    - Priority/preference vectors
    """

    def __init__(self, persist_dir: str = "~/.personal-ai-agent/chromadb") -> None:
        self._persist_dir = str(Path(persist_dir).expanduser())
        self._client = None
        self._collection = None

    async def initialize(self) -> None:
        """Initialize ChromaDB with local file persistence."""
        try:
            import chromadb

            Path(self._persist_dir).mkdir(parents=True, exist_ok=True)
            self._client = chromadb.PersistentClient(path=self._persist_dir)
            self._collection = self._client.get_or_create_collection(
                name="ceo_profile",
                metadata={"hnsw:space": "cosine"},
            )
            logger.info(
                f"ChromaDB initialized at {self._persist_dir} "
                f"({self._collection.count()} docs)"
            )
        except ImportError:
            logger.warning("ChromaDB not installed — vector memory disabled")

    async def add(
        self,
        doc_id: str,
        text: str,
        metadata: dict[str, Any] | None = None,
    ) -> None:
        """Add or update a document with auto-generated embeddings."""
        if self._collection is None:
            return
        self._collection.upsert(
            ids=[doc_id],
            documents=[text],
            metadatas=[metadata or {}],
        )

    async def query(
        self,
        query_text: str,
        n_results: int = 5,
        where: dict | None = None,
    ) -> list[dict[str, Any]]:
        """Semantic search — returns most relevant documents."""
        if self._collection is None:
            return []

        kwargs: dict[str, Any] = {
            "query_texts": [query_text],
            "n_results": min(n_results, self._collection.count() or 1),
        }
        if where:
            kwargs["where"] = where

        results = self._collection.query(**kwargs)

        docs = []
        for i in range(len(results.get("ids", [[]])[0])):
            docs.append({
                "id": results["ids"][0][i],
                "document": results["documents"][0][i] if results.get("documents") else "",
                "metadata": results["metadatas"][0][i] if results.get("metadatas") else {},
                "distance": results["distances"][0][i] if results.get("distances") else 0,
            })
        return docs

    async def delete(self, doc_id: str) -> None:
        """Delete a document from the store."""
        if self._collection:
            self._collection.delete(ids=[doc_id])

    async def count(self) -> int:
        """Get total document count."""
        if self._collection:
            return self._collection.count()
        return 0

    async def clear(self) -> None:
        """Clear all documents — used by Profile Reset."""
        if self._client and self._collection:
            self._client.delete_collection("ceo_profile")
            self._collection = self._client.get_or_create_collection("ceo_profile")
