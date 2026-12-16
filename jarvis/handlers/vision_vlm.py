"""Local Vision-Language Model (VLM) Screen Analyzer via Ollama."""

from __future__ import annotations

import base64
import io
from typing import Any

import httpx
import mss
from PIL import Image

from jarvis.core.tools import registry


@registry.register(
    name="analyze_screen_with_vlm",
    description="Capture the current screen and ask a local Vision-Language Model (qwen2-vl) what is visible or where to click.",
    parameters={
        "type": "object",
        "properties": {
            "prompt": {"type": "string", "description": "Question about the screen, e.g. 'Where is the Send button?'"},
            "model": {"type": "string", "default": "qwen2-vl:7b"},
        },
        "required": ["prompt"],
    },
)
async def analyze_screen_with_vlm(prompt: str, model: str = "qwen2-vl:7b") -> dict[str, Any]:
    with mss.mss() as sct:
        shot = sct.grab(sct.monitors[1])
        img = Image.frombytes("RGB", shot.size, shot.bgra, "raw", "BGRX")

    buf = io.BytesIO()
    img.save(buf, format="PNG")
    b64 = base64.b64encode(buf.getvalue()).decode("utf-8")

    async with httpx.AsyncClient(timeout=60) as client:
        resp = await client.post(
            "http://localhost:11434/api/generate",
            json={"model": model, "prompt": prompt, "images": [b64], "stream": False},
        )
        resp.raise_for_status()
        return {"analysis": resp.json().get("response", "")}
