"""Autonomous Mission Mode: SQLite-backed state machine with approval & cancellation."""

from __future__ import annotations

import json
import sqlite3
import uuid
from pathlib import Path
from typing import Any

from jarvis.core.guardian import is_halted, log_action
from jarvis.core.tools import registry

MISSION_DB = Path(__file__).resolve().parent.parent.parent / "jarvis_missions.db"


def _db() -> sqlite3.Connection:
    conn = sqlite3.connect(MISSION_DB)
    conn.execute(
        """CREATE TABLE IF NOT EXISTS missions (
            id TEXT PRIMARY KEY,
            objective TEXT,
            state TEXT,
            steps TEXT,
            result TEXT,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )"""
    )
    conn.commit()
    return conn


@registry.register(
    name="run_mission",
    description="Create, plan, and track a persistent multi-step mission in SQLite.",
    parameters={
        "type": "object",
        "properties": {
            "objective": {"type": "string"},
            "require_approval": {"type": "boolean", "default": True},
        },
        "required": ["objective"],
    },
)
def run_mission(objective: str, require_approval: bool = True) -> dict[str, Any]:
    if is_halted():
        return {"error": "Blocked: Emergency stop is active."}
    mission_id = uuid.uuid4().hex[:8]
    steps = [
        {"step": 1, "action": "analyze_objective", "status": "done"},
        {"step": 2, "action": "gather_local_context", "status": "pending"},
        {"step": 3, "action": "execute_or_wait_approval", "status": "pending"},
    ]
    state = "WAITING_APPROVAL" if require_approval else "RUNNING"
    with _db() as conn:
        conn.execute(
            "INSERT INTO missions (id, objective, state, steps, result) VALUES (?, ?, ?, ?, ?)",
            (mission_id, objective, state, json.dumps(steps), json.dumps({"verified": False})),
        )
    log_action("run_mission", {"mission_id": mission_id, "objective": objective}, state)
    return {"mission_id": mission_id, "objective": objective, "state": state, "steps": steps}


@registry.register(
    name="cancel_mission",
    description="Cancel an active or waiting mission by its mission_id.",
    parameters={
        "type": "object",
        "properties": {"mission_id": {"type": "string"}},
        "required": ["mission_id"],
    },
)
def cancel_mission(mission_id: str) -> dict[str, Any]:
    with _db() as conn:
        cur = conn.execute("UPDATE missions SET state='CANCELLED' WHERE id=?", (mission_id,))
        if cur.rowcount == 0:
            return {"error": f"Mission '{mission_id}' not found."}
    log_action("cancel_mission", {"mission_id": mission_id}, "CANCELLED")
    return {"mission_id": mission_id, "state": "CANCELLED"}
