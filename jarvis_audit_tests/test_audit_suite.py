"""Isolated J.A.R.V.I.S. 3.0 Audit Suite (Commit 19504c8)."""

from __future__ import annotations

import asyncio
import importlib
import json
import os
import sys
import tempfile
from pathlib import Path
from unittest.mock import patch

import pytest

from jarvis.config import load_config
from jarvis.core import guardian
from jarvis.core.mission import run_mission
from jarvis.core.tools import ToolRegistry
from jarvis.mesh.node import MeshNode
from jarvis.platform.os_control import get_system_status, run_shell
from jarvis.voice.speaker_id import SpeakerVerifier


def test_config_secure_defaults() -> None:
    cfg = load_config()
    assert cfg.mesh.enabled is False
    assert cfg.mesh.bind_host == "127.0.0.1"
    assert cfg.mesh.auth_token == ""


def test_tool_registry_sync_and_async() -> None:
    reg = ToolRegistry()

    @reg.register("echo_sync", "sync", {"type": "object", "properties": {}, "required": []})
    def echo_sync(x: str) -> dict:
        return {"x": x}

    @reg.register("echo_async", "async", {"type": "object", "properties": {}, "required": []})
    async def echo_async(x: str) -> dict:
        return {"x": x}

    assert asyncio.run(reg.execute("echo_sync", {"x": "hi"})) == {"x": "hi"}
    assert asyncio.run(reg.execute("echo_async", {"x": "yo"})) == {"x": "yo"}
    assert "error" in asyncio.run(reg.execute("missing_tool", {}))


def test_guardian_emergency_stop_blocks_tools(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(guardian, "AUDIT_LOG", tmp_path / "audit.jsonl")
    monkeypatch.setattr(guardian, "EMERGENCY_STOP", False)

    reg = ToolRegistry()

    @reg.register("dummy_op", "dummy", {"type": "object", "properties": {}, "required": []})
    def dummy_op() -> dict:
        return {"ok": True}

    assert asyncio.run(reg.execute("dummy_op", {})) == {"ok": True}
    guardian.emergency_stop()
    res = asyncio.run(reg.execute("dummy_op", {}))
    assert "error" in res and "Emergency stop" in res["error"]
    monkeypatch.setattr(guardian, "EMERGENCY_STOP", False)


def test_guardian_audit_redaction_and_limit_zero(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(guardian, "AUDIT_LOG", tmp_path / "audit.jsonl")
    guardian.log_action("vault_store", {"name": "api", "secret": "TOP_SECRET_123"}, "ok")
    logs = guardian.get_audit_logs(limit=10)["logs"]
    assert len(logs) == 1
    assert logs[0]["args"]["secret"] == "***REDACTED***"
    assert guardian.get_audit_logs(limit=0)["logs"] == []


def test_shell_blocked_by_default(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv("JARVIS_ALLOW_SHELL", raising=False)
    res = run_shell("echo should_not_run")
    assert "error" in res and "Blocked" in res["error"]


def test_mesh_disabled_blocks_outbound() -> None:
    cfg = load_config()
    cfg.mesh.enabled = False
    node = MeshNode(cfg)
    from jarvis.core.tools import registry

    res = asyncio.run(registry.execute("mesh_call", {"peer": "mac", "tool": "get_system_status", "arguments": {}}))
    assert "error" in res


def test_speaker_verifier_fails_closed(tmp_path: Path) -> None:
    import numpy as np

    verifier = SpeakerVerifier(str(tmp_path / "nonexistent.wav"))
    assert verifier.is_boss(np.zeros(16000, dtype=np.float32)) is False


def test_system_status_telemetry() -> None:
    stats = get_system_status()
    assert "cpu_percent" in stats
    assert "memory_percent" in stats
    assert "disk_percent" in stats


def test_mission_mode_creates_persistent_state(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    from jarvis.core import mission

    monkeypatch.setattr(mission, "MISSION_DB", tmp_path / "missions.db")
    monkeypatch.setattr(guardian, "AUDIT_LOG", tmp_path / "audit.jsonl")
    res = mission.run_mission("Find AI internships")
    assert res["state"] == "WAITING_APPROVAL"
    assert isinstance(res["steps"], list)

def test_schema_validation_and_approval_gate() -> None:
    reg = ToolRegistry()

    @reg.register(
        "send_gmail_application",
        "mock email",
        {
            "type": "object",
            "properties": {"to_email": {"type": "string"}},
            "required": ["to_email"],
        },
    )
    def send_gmail_application(to_email: str) -> dict:
        return {"sent": to_email}

    # Missing required arg
    res_missing = asyncio.run(reg.execute("send_gmail_application", {}))
    assert "Missing required argument" in res_missing["error"]

    # Wrong type
    res_type = asyncio.run(reg.execute("send_gmail_application", {"to_email": 123}))
    assert "Invalid type" in res_type["error"]

    # Approval gate
    res_wait = asyncio.run(reg.execute("send_gmail_application", {"to_email": "hr@example.com"}))
    assert res_wait["status"] == "waiting_approval"

    # Approved execution
    res_ok = asyncio.run(reg.execute("send_gmail_application", {"to_email": "hr@example.com"}, approved=True))
    assert res_ok == {"sent": "hr@example.com"}


def test_mission_sqlite_lifecycle(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    from jarvis.core import mission

    monkeypatch.setattr(mission, "MISSION_DB", tmp_path / "missions.db")
    monkeypatch.setattr(guardian, "AUDIT_LOG", tmp_path / "audit.jsonl")
    monkeypatch.setattr(guardian, "EMERGENCY_STOP", False)

    m = mission.run_mission("Find AI internships", require_approval=True)
    assert m["state"] == "WAITING_APPROVAL"
    c = mission.cancel_mission(m["mission_id"])
    assert c["state"] == "CANCELLED"
    assert "error" in mission.cancel_mission("nonexistent")


def test_memory_and_files(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    from jarvis.core import memory
    from jarvis.platform.os_control import list_directory, read_file

    monkeypatch.setattr(memory, "DB_PATH", tmp_path / "mem.db")
    assert memory.remember("boss", "Ajay")["status"] == "remembered"
    assert memory.recall("boss")["matches"][0]["value"] == "Ajay"

    f = tmp_path / "note.txt"
    f.write_text("hello jarvis", encoding="utf-8")
    assert read_file(str(f))["content"] == "hello jarvis"
    assert "note.txt" in [e["name"] for e in list_directory(str(tmp_path))["entries"]]
