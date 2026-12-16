"""Smart Home & Facility Control (Home Assistant REST API)."""

from __future__ import annotations

import os
from typing import Any

import httpx

from jarvis.core.tools import registry


@registry.register(
    name="control_smart_home",
    description="Control smart home devices (lights, climate, switches, locks) via Home Assistant.",
    parameters={
        "type": "object",
        "properties": {
            "domain": {"type": "string", "description": "e.g., light, switch, climate, lock"},
            "service": {"type": "string", "description": "e.g., turn_on, turn_off, set_temperature"},
            "entity_id": {"type": "string", "description": "e.g., light.living_room"},
        },
        "required": ["domain", "service", "entity_id"],
    },
)
async def control_smart_home(domain: str, service: str, entity_id: str) -> dict[str, Any]:
    ha_url = os.getenv("HOME_ASSISTANT_URL", "").rstrip("/")
    ha_token = os.getenv("HOME_ASSISTANT_TOKEN", "")
    if not ha_url or not ha_token:
        return {"error": "Set HOME_ASSISTANT_URL and HOME_ASSISTANT_TOKEN in .env."}

    url = f"{ha_url}/api/services/{domain}/{service}"
    headers = {"Authorization": f"Bearer {ha_token}", "Content-Type": "application/json"}
    async with httpx.AsyncClient(timeout=10) as client:
        resp = await client.post(url, headers=headers, json={"entity_id": entity_id})
        resp.raise_for_status()
        return {"status": "ok", "entity_id": entity_id, "service": f"{domain}.{service}"}
