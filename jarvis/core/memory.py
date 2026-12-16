"""Long-term local memory store (SQLite) for J.A.R.V.I.S. 2.0."""

from __future__ import annotations

import sqlite3
from pathlib import Path
from typing import Any

from jarvis.core.tools import registry

DB_PATH = Path(__file__).resolve().parent.parent.parent / "jarvis_memory.db"


def _init_db() -> sqlite3.Connection:
    conn = sqlite3.connect(DB_PATH)
    conn.execute(
        "CREATE TABLE IF NOT EXISTS memories (id INTEGER PRIMARY KEY AUTOINCREMENT, key TEXT UNIQUE, value TEXT, updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP)"
    )
    conn.commit()
    return conn


@registry.register(
    name="remember",
    description="Save a fact, preference, contact, or note to long-term memory.",
    parameters={
        "type": "object",
        "properties": {
            "key": {"type": "string", "description": "Short topic or label"},
            "value": {"type": "string", "description": "Information to remember"},
        },
        "required": ["key", "value"],
    },
)
def remember(key: str, value: str) -> dict[str, Any]:
    with _init_db() as conn:
        conn.execute(
            "INSERT INTO memories (key, value) VALUES (?, ?) ON CONFLICT(key) DO UPDATE SET value=excluded.value, updated_at=CURRENT_TIMESTAMP",
            (key.lower(), value),
        )
    return {"status": "remembered", "key": key}


@registry.register(
    name="recall",
    description="Search long-term memory for a saved fact, preference, or contact.",
    parameters={
        "type": "object",
        "properties": {"query": {"type": "string", "description": "Keyword to search"}},
        "required": ["query"],
    },
)
def recall(query: str) -> dict[str, Any]:
    with _init_db() as conn:
        rows = conn.execute(
            "SELECT key, value FROM memories WHERE key LIKE ? OR value LIKE ? LIMIT 10",
            (f"%{query.lower()}%", f"%{query}%"),
        ).fetchall()
    return {"matches": [{"key": k, "value": v} for k, v in rows]}
