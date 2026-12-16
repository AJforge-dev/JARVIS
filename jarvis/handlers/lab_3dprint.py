"""3D Printer & Lab Fabrication Control (OctoPrint / Moonraker REST API)."""

from __future__ import annotations

import os
from typing import Any

import httpx

from jarvis.core.tools import registry


@registry.register(
    name="control_3d_printer",
    description="Check status or pause/resume/cancel a 3D print via OctoPrint.",
    parameters={
        "type": "object",
        "properties": {
            "action": {"type": "string", "enum": ["status", "pause", "resume", "cancel"]},
        },
        "required": ["action"],
    },
)
async def control_3d_printer(action: str) -> dict[str, Any]:
    url = os.getenv("OCTOPRINT_URL", "").rstrip("/")
    api_key = os.getenv("OCTOPRINT_API_KEY", "")
    if not url or not api_key:
        return {"error": "Set OCTOPRINT_URL and OCTOPRINT_API_KEY in .env."}

    headers = {"X-Api-Key": api_key}
    async with httpx.AsyncClient(timeout=10) as client:
        if action == "status":
            resp = await client.get(f"{url}/api/job", headers=headers)
            resp.raise_for_status()
            return resp.json()
        resp = await client.post(f"{url}/api/job", headers=headers, json={"command": action})
        resp.raise_for_status()
        return {"status": "ok", "action": action}
