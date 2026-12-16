"""Cross-Device Mesh Server & Client (WebSockets + Token Auth)."""

from __future__ import annotations

import json
import logging
from typing import Any

import websockets

from jarvis.config import JarvisConfig
from jarvis.core.tools import registry

logger = logging.getLogger("jarvis.mesh")


class MeshNode:
    def __init__(self, config: JarvisConfig) -> None:
        self.config = config
        self._register_mesh_tool()

    def _register_mesh_tool(self) -> None:
        @registry.register(
            name="mesh_call",
            description=(
                "Execute a tool on a remote peer device (e.g., 'mac', 'windows', 'pi'). "
                "Use this when the user asks to access files, apps, or screen on another machine."
            ),
            parameters={
                "type": "object",
                "properties": {
                    "peer": {"type": "string", "description": "Peer name from config.json"},
                    "tool": {"type": "string", "description": "Tool name to execute on the peer"},
                    "arguments": {"type": "object", "description": "Arguments for the tool"},
                },
                "required": ["peer", "tool", "arguments"],
            },
        )
        async def mesh_call(peer: str, tool: str, arguments: dict[str, Any]) -> dict[str, Any]:
            if not self.config.mesh.enabled:
                return {"error": "Mesh networking is disabled."}
            if not self.config.mesh.auth_token or self.config.mesh.auth_token == "CHANGE_ME_TO_A_STRONG_SECRET":
                return {"error": "Mesh auth_token is not configured."}
            url = self.config.mesh.peers.get(peer)
            if not url:
                return {"error": f"Unknown peer '{peer}'. Known: {list(self.config.mesh.peers.keys())}"}
            try:
                async with websockets.connect(url, open_timeout=5) as ws:
                    await ws.send(
                        json.dumps(
                            {
                                "auth": self.config.mesh.auth_token,
                                "tool": tool,
                                "arguments": arguments,
                            }
                        )
                    )
                    reply = await ws.recv()
                    return json.loads(reply)
            except Exception as exc:
                return {"error": f"Mesh call to {peer} failed: {exc}"}

    async def _handle_client(self, websocket: Any) -> None:
        try:
            raw = await websocket.recv()
            payload = json.loads(raw)
            if payload.get("auth") != self.config.mesh.auth_token:
                await websocket.send(json.dumps({"error": "Unauthorized"}))
                return
            tool = payload.get("tool", "")
            args = payload.get("arguments", {})
            result = await registry.execute(tool, args)
            await websocket.send(json.dumps(result, default=str))
        except Exception as exc:
            await websocket.send(json.dumps({"error": str(exc)}))

    async def start_server(self) -> None:
        if not self.config.mesh.enabled:
            return
        if not self.config.mesh.auth_token or self.config.mesh.auth_token == "CHANGE_ME_TO_A_STRONG_SECRET":
            logger.error("Refusing to start Mesh server without a strong auth_token.")
            return
        logger.info("Starting Jarvis Mesh Node '%s' on %s:%d", self.config.node_name, self.config.mesh.bind_host, self.config.mesh.port)
        async with websockets.serve(self._handle_client, self.config.mesh.bind_host, self.config.mesh.port):
            await asyncio.Future()  # run forever


import asyncio  # noqa: E402
