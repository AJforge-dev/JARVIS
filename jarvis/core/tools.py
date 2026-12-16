"""Tool registry for J.A.R.V.I.S. 2.0 LLM function calling."""

from __future__ import annotations

import inspect
from dataclasses import dataclass
from typing import Any, Callable


@dataclass
class ToolSpec:
    name: str
    description: str
    parameters: dict[str, Any]
    fn: Callable[..., Any]


class ToolRegistry:
    def __init__(self) -> None:
        self._tools: dict[str, ToolSpec] = {}

    def register(
        self,
        name: str,
        description: str,
        parameters: dict[str, Any],
    ) -> Callable[[Callable[..., Any]], Callable[..., Any]]:
        def decorator(fn: Callable[..., Any]) -> Callable[..., Any]:
            self._tools[name] = ToolSpec(
                name=name,
                description=description,
                parameters=parameters,
                fn=fn,
            )
            return fn

        return decorator

    def openai_schemas(self) -> list[dict[str, Any]]:
        return [
            {
                "type": "function",
                "function": {
                    "name": spec.name,
                    "description": spec.description,
                    "parameters": spec.parameters,
                },
            }
            for spec in self._tools.values()
        ]

    async def execute(self, name: str, arguments: dict[str, Any]) -> Any:
        from jarvis.core.guardian import is_halted, log_action

        if is_halted() and name not in {"get_audit_logs", "emergency_stop"}:
            log_action(name, arguments, "blocked_by_emergency_stop")
            return {"error": "Blocked: Emergency stop is active."}
        spec = self._tools.get(name)
        if not spec:
            return {"error": f"Unknown tool: {name}"}
        try:
            if inspect.iscoroutinefunction(spec.fn):
                result = await spec.fn(**arguments)
            else:
                result = spec.fn(**arguments)
            log_action(name, arguments, "ok")
            return result
        except Exception as exc:
            log_action(name, arguments, f"error:{exc}")
            return {"error": str(exc)}


registry = ToolRegistry()
