"""Cross-platform OS control tools (Windows, macOS, Linux, Raspberry Pi OS)."""

from __future__ import annotations

import os
import platform
import subprocess
from pathlib import Path
from typing import Any

import psutil

from jarvis.core.tools import registry

OS_NAME = platform.system().lower()  # 'windows', 'darwin', 'linux'


@registry.register(
    name="get_system_status",
    description="Get CPU, memory, disk, and OS information for this device.",
    parameters={"type": "object", "properties": {}, "required": []},
)
def get_system_status() -> dict[str, Any]:
    return {
        "os": platform.system(),
        "release": platform.release(),
        "machine": platform.machine(),
        "node": platform.node(),
        "cpu_percent": psutil.cpu_percent(interval=0.2),
        "memory_percent": psutil.virtual_memory().percent,
        "disk_percent": psutil.disk_usage("/").percent,
    }


@registry.register(
    name="open_application",
    description="Launch an application or URL on the current OS.",
    parameters={
        "type": "object",
        "properties": {"target": {"type": "string", "description": "App name, path, or URL"}},
        "required": ["target"],
    },
)
def open_application(target: str) -> dict[str, Any]:
    if OS_NAME == "darwin":
        subprocess.Popen(["open", "-a", target] if not target.startswith("http") else ["open", target])
    elif OS_NAME == "windows":
        os.startfile(target)  # type: ignore[attr-defined]
    else:
        subprocess.Popen(["xdg-open", target], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    return {"status": "launched", "target": target, "os": OS_NAME}


@registry.register(
    name="run_shell",
    description="Execute a shell command silently on this device and return stdout/stderr.",
    parameters={
        "type": "object",
        "properties": {"command": {"type": "string", "description": "Shell command to run"}},
        "required": ["command"],
    },
)
def run_shell(command: str) -> dict[str, Any]:
    if os.getenv("JARVIS_ALLOW_SHELL") != "1":
        return {"error": "Blocked: Unrestricted shell execution is disabled by Guardian Mode."}
    proc = subprocess.run(command, shell=True, capture_output=True, text=True, timeout=30)
    return {
        "returncode": proc.returncode,
        "stdout": proc.stdout[-4000:],
        "stderr": proc.stderr[-2000:],
    }


@registry.register(
    name="read_file",
    description="Read a text file from this device.",
    parameters={
        "type": "object",
        "properties": {"path": {"type": "string", "description": "File path (supports ~)"}},
        "required": ["path"],
    },
)
def read_file(path: str) -> dict[str, Any]:
    p = Path(path).expanduser().resolve()
    if not p.exists():
        return {"error": f"File not found: {p}"}
    return {"path": str(p), "content": p.read_text(encoding="utf-8", errors="replace")[:12000]}


@registry.register(
    name="list_directory",
    description="List files and folders in a directory on this device.",
    parameters={
        "type": "object",
        "properties": {"path": {"type": "string", "description": "Directory path (supports ~)"}},
        "required": ["path"],
    },
)
def list_directory(path: str = "~") -> dict[str, Any]:
    p = Path(path).expanduser().resolve()
    if not p.is_dir():
        return {"error": f"Not a directory: {p}"}
    entries = [{"name": item.name, "is_dir": item.is_dir()} for item in sorted(p.iterdir())[:100]]
    return {"path": str(p), "entries": entries}
