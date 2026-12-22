"""Small, user-controlled SQLite memory store for explicitly saved facts."""
from __future__ import annotations

import re
import sqlite3
from datetime import datetime, timezone
from pathlib import Path

from .config import settings

_STOPWORDS = {
    "che", "chi", "come", "cosa", "dove", "quando", "quale", "quali", "quanto",
    "perche", "perché", "sono", "della", "delle", "dello", "degli", "dell", "alla",
    "alle", "allo", "agli", "con", "per", "tra", "fra", "una", "uno", "un", "gli",
    "the", "and", "for", "with", "from", "that", "this", "what", "when", "where",
    "which", "who", "how", "are", "was", "were", "you", "your", "have", "has",
    "into", "about", "there", "their", "them", "then", "than", "can", "could",
}


class MemoryStore:
    def __init__(self, path: str | None = None):
        self.path = str(Path(path or settings.database_path).expanduser())
        Path(self.path).parent.mkdir(parents=True, exist_ok=True)
        self._initialize()

    def _connect(self) -> sqlite3.Connection:
        connection = sqlite3.connect(self.path, timeout=10)
        connection.row_factory = sqlite3.Row
        return connection

    def _initialize(self) -> None:
        with self._connect() as db:
            db.execute(
                """
                CREATE TABLE IF NOT EXISTS memories (
                    key TEXT PRIMARY KEY,
                    value TEXT NOT NULL,
                    updated_at TEXT NOT NULL
                )
                """
            )

    def save(self, key: str, value: str) -> dict:
        key = key.strip()
        value = value.strip()
        if not key or len(key) > 100:
            raise ValueError("La chiave deve contenere da 1 a 100 caratteri.")
        if not value or len(value) > 2000:
            raise ValueError("Il valore deve contenere da 1 a 2000 caratteri.")
        sensitive_labels = ("password", "passphrase", "api key", "access token", "refresh token", "secret", "credential")
        if any(label in key.casefold() or label in value.casefold() for label in sensitive_labels):
            raise ValueError("Non salvo password, chiavi API, token o credenziali nella memoria JARVIS.")
        if re.search(r"(?i)\b(sk-or-v1-|sk-[a-z0-9]{12,}|ghp_[a-z0-9]{20,}|bearer\s+[a-z0-9._-]{16,})", value):
            raise ValueError("Il contenuto sembra una credenziale o un token e non può essere salvato.")
        with self._connect() as db:
            count = db.execute("SELECT COUNT(*) FROM memories").fetchone()[0]
            exists = db.execute("SELECT 1 FROM memories WHERE key = ?", (key,)).fetchone()
            if not exists and count >= settings.max_memory_items:
                raise ValueError("Memoria piena: elimina un elemento prima di salvarne un altro.")
            stamp = datetime.now(timezone.utc).isoformat()
            db.execute(
                "INSERT INTO memories(key, value, updated_at) VALUES (?, ?, ?) "
                "ON CONFLICT(key) DO UPDATE SET value=excluded.value, updated_at=excluded.updated_at",
                (key, value, stamp),
            )
        return {"key": key, "saved": True}

    def search(self, query: str = "", limit: int = 20) -> list[dict]:
        query = query.strip()
        limit = max(1, min(int(limit), 50))
        with self._connect() as db:
            if query:
                tokens = [
                    token for token in dict.fromkeys(re.findall(r"[\wÀ-ÿ]+", query.casefold()))
                    if len(token) >= 3 and token not in _STOPWORDS
                ][:8]
                if not tokens:
                    tokens = [query]
                clauses = " OR ".join("key LIKE ? OR value LIKE ?" for _ in tokens)
                params: list[str] = []
                for token in tokens:
                    params.extend((f"%{token}%", f"%{token}%"))
                rows = db.execute(
                    f"SELECT key, value, updated_at FROM memories WHERE {clauses} ORDER BY updated_at DESC",
                    params,
                ).fetchall()
                ranked = []
                for row in rows:
                    item = dict(row)
                    haystack = f"{item['key']} {item['value']}".casefold()
                    item["_score"] = sum(1 for token in tokens if token in haystack)
                    ranked.append(item)
                ranked.sort(key=lambda item: (item.pop("_score"), item["updated_at"]), reverse=True)
                return ranked[:limit]

            rows = db.execute(
                "SELECT key, value, updated_at FROM memories ORDER BY updated_at DESC LIMIT ?",
                (limit,),
            ).fetchall()
        return [dict(row) for row in rows]

    def count(self) -> int:
        with self._connect() as db:
            return int(db.execute("SELECT COUNT(*) FROM memories").fetchone()[0])

    def forget(self, key: str) -> bool:
        with self._connect() as db:
            cursor = db.execute("DELETE FROM memories WHERE key = ?", (key.strip(),))
            return cursor.rowcount > 0


memory = MemoryStore()
