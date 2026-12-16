"""Unit tests for J.A.R.V.I.S. 2.0 core components."""

import asyncio
import unittest

from jarvis.config import load_config
from jarvis.core.tools import registry


class TestJarvisV2(unittest.TestCase):
    def test_config_loads(self) -> None:
        cfg = load_config()
        self.assertEqual(cfg.llm.provider, "ollama")
        self.assertGreater(cfg.mesh.port, 0)

    def test_tool_registry_executes_sync_and_async(self) -> None:
        @registry.register(
            name="test_echo",
            description="Echo test",
            parameters={"type": "object", "properties": {"msg": {"type": "string"}}, "required": ["msg"]},
        )
        def test_echo(msg: str) -> dict:
            return {"echo": msg}

        result = asyncio.run(registry.execute("test_echo", {"msg": "hello"}))
        self.assertEqual(result, {"echo": "hello"})

    def test_unknown_tool_returns_error(self) -> None:
        result = asyncio.run(registry.execute("nonexistent_tool_xyz", {}))
        self.assertIn("error", result)


if __name__ == "__main__":
    unittest.main()
