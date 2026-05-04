"""
Security Layer — Full Implementation
─────────────────────────────────────
AES-256-GCM encryption, secure vault, MFA (TOTP), immutable audit logger,
role-based access matrix, and OAuth token encryption.

Owner: Security Engineer
Phase: 4E (Weeks 16-17), Phase 8 (Weeks 26-27)
"""

import hashlib
import json
import logging
import os
import secrets
from datetime import datetime
from pathlib import Path
from typing import Any

from cryptography.hazmat.primitives.ciphers.aead import AESGCM

logger = logging.getLogger(__name__)

# ─── AES-256-GCM Encryption ───


class Encryption:
    """
    AES-256-GCM authenticated encryption for all local data at rest.
    The key is derived from a master password or stored in OS keychain.
    """

    NONCE_SIZE = 12  # 96 bits as recommended for GCM

    def __init__(self, key: bytes | None = None) -> None:
        self._key = key or AESGCM.generate_key(bit_length=256)
        self._aesgcm = AESGCM(self._key)

    @property
    def key(self) -> bytes:
        return self._key

    def encrypt(self, plaintext: bytes, associated_data: bytes | None = None) -> bytes:
        """
        Encrypt data with AES-256-GCM.
        Returns: nonce (12 bytes) + ciphertext + auth tag.
        """
        nonce = os.urandom(self.NONCE_SIZE)
        ciphertext = self._aesgcm.encrypt(nonce, plaintext, associated_data)
        return nonce + ciphertext

    def decrypt(self, data: bytes, associated_data: bytes | None = None) -> bytes:
        """
        Decrypt AES-256-GCM encrypted data.
        Input: nonce (12 bytes) + ciphertext + auth tag.
        """
        nonce = data[:self.NONCE_SIZE]
        ciphertext = data[self.NONCE_SIZE:]
        return self._aesgcm.decrypt(nonce, ciphertext, associated_data)

    def encrypt_string(self, text: str) -> str:
        """Encrypt a string, return hex-encoded ciphertext."""
        encrypted = self.encrypt(text.encode("utf-8"))
        return encrypted.hex()

    def decrypt_string(self, hex_data: str) -> str:
        """Decrypt a hex-encoded ciphertext back to string."""
        decrypted = self.decrypt(bytes.fromhex(hex_data))
        return decrypted.decode("utf-8")


# ─── Secure Vault ───


class VaultManager:
    """
    Encrypted local document store for confidential files.
    All files stored as AES-256-GCM encrypted blobs with metadata index.
    """

    def __init__(self, vault_path: str, encryption: Encryption) -> None:
        self._vault_path = Path(vault_path).expanduser()
        self._encryption = encryption
        self._index_path = self._vault_path / ".index.enc"
        self._vault_path.mkdir(parents=True, exist_ok=True)

    def _load_index(self) -> dict[str, dict]:
        """Load encrypted vault index."""
        if not self._index_path.exists():
            return {}
        try:
            encrypted = self._index_path.read_bytes()
            decrypted = self._encryption.decrypt(encrypted)
            return json.loads(decrypted)
        except Exception:
            return {}

    def _save_index(self, index: dict) -> None:
        """Save vault index encrypted."""
        data = json.dumps(index).encode("utf-8")
        encrypted = self._encryption.encrypt(data)
        self._index_path.write_bytes(encrypted)

    async def store(
        self, doc_id: str, content: bytes, metadata: dict[str, Any]
    ) -> None:
        """Encrypt and store a document in the vault."""
        # Encrypt file content
        encrypted_content = self._encryption.encrypt(content)
        file_path = self._vault_path / f"{doc_id}.vault"
        file_path.write_bytes(encrypted_content)

        # Update index
        index = self._load_index()
        index[doc_id] = {
            **metadata,
            "stored_at": datetime.now().isoformat(),
            "size_bytes": len(content),
            "file": str(file_path),
        }
        self._save_index(index)
        logger.info(f"Vault: stored document {doc_id}")

    async def retrieve(self, doc_id: str) -> bytes | None:
        """Retrieve and decrypt a document from the vault."""
        file_path = self._vault_path / f"{doc_id}.vault"
        if not file_path.exists():
            return None
        encrypted = file_path.read_bytes()
        return self._encryption.decrypt(encrypted)

    async def search(self, query: str, role: str) -> list[dict]:
        """Search vault index, scoped to role-based access."""
        index = self._load_index()
        results = []
        for doc_id, meta in index.items():
            # Check role-based access
            doc_roles = meta.get("allowed_roles", ["ceo"])
            if role in doc_roles or role == "ceo":
                if query.lower() in json.dumps(meta).lower():
                    results.append({"id": doc_id, **meta})
        return results

    async def delete(self, doc_id: str) -> None:
        """Securely delete a document from the vault."""
        file_path = self._vault_path / f"{doc_id}.vault"
        if file_path.exists():
            # Overwrite with random data before deleting
            file_path.write_bytes(os.urandom(file_path.stat().st_size))
            file_path.unlink()
        index = self._load_index()
        index.pop(doc_id, None)
        self._save_index(index)


# ─── Immutable Audit Logger ───


class AuditLogger:
    """
    Immutable, write-once audit trail with timestamp and hash.
    Each entry is hash-chained to prevent tampering.
    """

    def __init__(self, db: Any) -> None:
        self._db = db
        self._last_hash: str = "GENESIS"

    async def log(
        self,
        action: str,
        actor: str,
        resource: str = "",
        sensitivity_level: int = 0,
    ) -> None:
        """Write immutable audit entry with hash chain."""
        timestamp = datetime.now().isoformat()
        data_string = f"{self._last_hash}:{action}:{actor}:{resource}:{timestamp}"
        data_hash = hashlib.sha256(data_string.encode()).hexdigest()

        await self._db.execute(
            """INSERT INTO audit_trail
               (action, actor, resource, sensitivity_level, data_hash)
               VALUES (?, ?, ?, ?, ?)""",
            (action, actor, resource, sensitivity_level, data_hash),
        )
        self._last_hash = data_hash
        logger.info(f"Audit: {action} by {actor} on {resource} [level={sensitivity_level}]")

    async def verify_integrity(self) -> tuple[bool, list[str]]:
        """Verify no audit log entries have been tampered with."""
        rows = await self._db.fetch_all(
            "SELECT * FROM audit_trail ORDER BY id ASC"
        )
        issues = []
        prev_hash = "GENESIS"

        for row in rows:
            expected_string = (
                f"{prev_hash}:{row['action']}:{row['actor']}:"
                f"{row['resource']}:{row['created_at']}"
            )
            expected_hash = hashlib.sha256(expected_string.encode()).hexdigest()
            if expected_hash != row["data_hash"]:
                issues.append(f"Entry {row['id']}: hash mismatch (tampered?)")
            prev_hash = row["data_hash"]

        return len(issues) == 0, issues

    async def get_access_log(
        self, since: str | None = None, actor: str | None = None
    ) -> list[dict]:
        """Get audit entries for CEO review."""
        conditions = []
        params: list[Any] = []
        if since:
            conditions.append("created_at >= ?")
            params.append(since)
        if actor:
            conditions.append("actor = ?")
            params.append(actor)

        where = f"WHERE {' AND '.join(conditions)}" if conditions else ""
        return await self._db.fetch_all(
            f"SELECT * FROM audit_trail {where} ORDER BY created_at DESC", tuple(params)
        )


# ─── MFA Provider ───


class MFAProvider:
    """Multi-factor authentication — TOTP (Time-based One-Time Password)."""

    @staticmethod
    def generate_secret() -> str:
        """Generate a new TOTP secret for a user."""
        import pyotp
        return pyotp.random_base32()

    @staticmethod
    def generate_totp(secret: str) -> str:
        """Generate current TOTP code."""
        import pyotp
        return pyotp.TOTP(secret).now()

    @staticmethod
    def verify_totp(secret: str, code: str) -> bool:
        """Verify a TOTP code (allows 30s window)."""
        import pyotp
        return pyotp.TOTP(secret).verify(code, valid_window=1)


# ─── Access Control Matrix ───


class AccessMatrix:
    """Role-based permission matrix for confidential access control."""

    ROLES: dict[str, dict[str, list[str]]] = {
        "ceo": {
            "permissions": ["*"],
            "sensitivity_levels": ["public", "internal", "confidential", "top_secret"],
        },
        "executive": {
            "permissions": ["financial", "strategic", "operational"],
            "sensitivity_levels": ["public", "internal", "confidential"],
        },
        "manager": {
            "permissions": ["operational", "team"],
            "sensitivity_levels": ["public", "internal"],
        },
        "employee": {
            "permissions": ["public"],
            "sensitivity_levels": ["public"],
        },
    }

    def check_permission(self, role: str, resource_type: str) -> bool:
        """Check if role has access to resource type."""
        role_config = self.ROLES.get(role, self.ROLES["employee"])
        permissions = role_config["permissions"]
        return "*" in permissions or resource_type in permissions

    def check_sensitivity(self, role: str, sensitivity: str) -> bool:
        """Check if role can access given sensitivity level."""
        role_config = self.ROLES.get(role, self.ROLES["employee"])
        return sensitivity in role_config["sensitivity_levels"]

    def get_max_sensitivity(self, role: str) -> str:
        """Get the maximum sensitivity level a role can access."""
        role_config = self.ROLES.get(role, self.ROLES["employee"])
        levels = role_config["sensitivity_levels"]
        return levels[-1] if levels else "public"
