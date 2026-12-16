"""Configuration loader for J.A.R.V.I.S. 2.0."""

from __future__ import annotations

import json
import os
import platform
from pathlib import Path
from typing import Any

from dotenv import load_dotenv
from pydantic import BaseModel, Field

load_dotenv()

BASE_DIR = Path(__file__).resolve().parent.parent
CONFIG_PATH = BASE_DIR / "config.json"


class LLMConfig(BaseModel):
    provider: str = "ollama"
    base_url: str = "http://localhost:11434/v1"
    model: str = "qwen2.5:7b"
    vision_model: str = "qwen2-vl:7b"
    api_key: str = "ollama"
    temperature: float = 0.2


class VoiceConfig(BaseModel):
    stt_model: str = "base.en"
    stt_device: str = "auto"
    tts_engine: str = "piper"
    piper_voice: str = "en_GB-alan-medium"
    edge_voice: str = "en-GB-RyanNeural"
    sample_rate: int = 16000


class MeshConfig(BaseModel):
    enabled: bool = False
    bind_host: str = "127.0.0.1"
    port: int = 8765
    auth_token: str = ""
    peers: dict[str, str] = Field(default_factory=dict)


class DaemonConfig(BaseModel):
    headless: bool = True
    hotkey: str = "<ctrl>+<shift>+<space>"


class JarvisConfig(BaseModel):
    node_name: str = Field(default_factory=lambda: platform.node().lower())
    wake_word: str = "hey_jarvis"
    wake_threshold: float = 0.5
    llm: LLMConfig = Field(default_factory=LLMConfig)
    voice: VoiceConfig = Field(default_factory=VoiceConfig)
    mesh: MeshConfig = Field(default_factory=MeshConfig)
    daemon: DaemonConfig = Field(default_factory=DaemonConfig)


def load_config(path: Path = CONFIG_PATH) -> JarvisConfig:
    data: dict[str, Any] = {}
    if path.exists():
        with path.open("r", encoding="utf-8") as f:
            data = json.load(f)

    # Environment overrides
    if env_token := os.getenv("JARVIS_MESH_TOKEN"):
        data.setdefault("mesh", {})["auth_token"] = env_token
    if env_model := os.getenv("JARVIS_LLM_MODEL"):
        data.setdefault("llm", {})["model"] = env_model
    if env_url := os.getenv("JARVIS_LLM_BASE_URL"):
        data.setdefault("llm", {})["base_url"] = env_url

    return JarvisConfig(**data)
