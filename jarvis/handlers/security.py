"""Defensive Cybersecurity & Network Audit Tools."""

from __future__ import annotations

from typing import Any

import psutil

from jarvis.core.tools import registry


@registry.register(
    name="network_audit",
    description="Inspect active listening ports and established connections on this device.",
    parameters={"type": "object", "properties": {}, "required": []},
)
def network_audit() -> dict[str, Any]:
    listening = []
    for conn in psutil.net_connections(kind="inet"):
        if conn.status == "LISTEN" and conn.laddr:
            listening.append({"ip": conn.laddr.ip, "port": conn.laddr.port, "pid": conn.pid})
    return {"listening_ports": listening[:50], "total_listening": len(listening)}
