"""Guardian Mode: Permission checks, audit logging, and emergency stop."""

from __future__ import annotations

import json
import logging
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from jarvis.core.tools import registry

AUDIT_LOG = Path(__file__).resolve().parent.parent.parent / "jarvis_audit.jsonl"
logger = logging.getLogger("jarvis.guardian")

EMERGENCY_STOP = False
_SENSITIVE_KEYS = {"secret", "password", "token", "auth", "api_key"}


def is_halted() -> bool:
    return EMERGENCY_STOP


def _redact(obj: Any) -> Any:
    if isinstance(obj, dict):
        return {
            k: ("***REDACTED***" if k.lower() in _SENSITIVE_KEYS else _redact(v))
            for k, v in obj.items()
        }
    return obj


def log_action(tool: str, args: dict[str, Any], status: str) -> None:
    entry = {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "tool": tool,
        "args": _redact(args),
        "status": status,
    }
    with AUDIT_LOG.open("a", encoding="utf-8") as f:
        f.write(json.dumps(entry, default=str) + "\n")


@registry.register(
    name="emergency_stop",
    description="Immediately halt all running autonomous tasks and lock destructive actions.",
    parameters={"type": "object", "properties": {}, "required": []},
)
def emergency_stop() -> dict[str, Any]:
    global EMERGENCY_STOP
    EMERGENCY_STOP = True
    log_action("emergency_stop", {}, "triggered")
    return {"status": "halted", "message": "Emergency stop activated. All autonomous tasks paused."}


@registry.register(
    name="get_audit_logs",
    description="Return the most recent Guardian Mode audit log entries.",
    parameters={
        "type": "object",
        "properties": {"limit": {"type": "integer", "default": 20}},
        "required": [],
    },
)
def get_audit_logs(limit: int = 20) -> dict[str, Any]:
    if limit <= 0 or not AUDIT_LOG.exists():
        return {"logs": []}
    lines = AUDIT_LOG.read_text(encoding="utf-8").splitlines()[-limit:]
    return {"logs": [json.loads(line) for line in reversed(lines) if line.strip()]}
