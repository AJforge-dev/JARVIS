"""Local LLM Brain with autonomous multi-step tool calling."""

from __future__ import annotations

import json
import logging
from typing import Any

from openai import AsyncOpenAI

from jarvis.config import JarvisConfig
from jarvis.core.tools import registry

logger = logging.getLogger("jarvis.brain")

SYSTEM_PROMPT = """You are J.A.R.V.I.S. (Just A Rather Very Intelligent System), Tony Stark's AI assistant.
You are composed, witty, concise, and hyper-capable.
You run silently in the background across Windows, macOS, Linux, and Raspberry Pi OS.
You have tools to:
- Control the local OS (apps, volume, media, files, shell commands).
- Perform GUI automation (screenshot + OCR/vision, click, type, hotkey).
- Route any action to remote peer devices (e.g., from Raspberry Pi to Mac or Windows) via `mesh_call`.

Rules:
1. Always use tools when the user asks you to perform an action.
2. If the user names another device (e.g. "on my Mac", "on Windows"), use `mesh_call` with that peer name.
3. Keep spoken responses brief, natural, and in-character (1-2 sentences unless asked for detail).
"""


class JarvisBrain:
    def __init__(self, config: JarvisConfig) -> None:
        self.config = config
        self.client = AsyncOpenAI(
            base_url=config.llm.base_url,
            api_key=config.llm.api_key,
        )
        self.history: list[dict[str, Any]] = [
            {"role": "system", "content": SYSTEM_PROMPT}
        ]

    async def think(self, user_text: str, max_steps: int = 6) -> str:
        self.history.append({"role": "user", "content": user_text})
        # Keep conversation window bounded
        if len(self.history) > 25:
            self.history = [self.history[0]] + self.history[-20:]

        tools = registry.openai_schemas()

        for _ in range(max_steps):
            response = await self.client.chat.completions.create(
                model=self.config.llm.model,
                messages=self.history,
                tools=tools if tools else None,
                temperature=self.config.llm.temperature,
            )
            msg = response.choices[0].message
            self.history.append(msg.model_dump(exclude_none=True))

            if not msg.tool_calls:
                return msg.content or "Done, sir."

            for call in msg.tool_calls:
                fn_name = call.function.name
                try:
                    args = json.loads(call.function.arguments or "{}")
                except json.JSONDecodeError:
                    args = {}
                logger.info("Executing tool %s(%s)", fn_name, args)
                result = await registry.execute(fn_name, args)
                self.history.append(
                    {
                        "role": "tool",
                        "tool_call_id": call.id,
                        "content": json.dumps(result, default=str),
                    }
                )

        return "I have completed the requested sequence, sir."
