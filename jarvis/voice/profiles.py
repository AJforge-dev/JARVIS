"""Voice Model / Profile Manager for uploading and switching cloned voices."""

from __future__ import annotations

import shutil
from pathlib import Path
from typing import Any

from jarvis.core.tools import registry

VOICES_DIR = Path(__file__).resolve().parent.parent.parent / "voices"
VOICES_DIR.mkdir(parents=True, exist_ok=True)


def get_voice_sample(profile_name: str) -> Path | None:
    """Return the .wav path for a named voice profile if it exists."""
    candidate = VOICES_DIR / f"{profile_name}.wav"
    if candidate.exists():
        return candidate
    return None


@registry.register(
    name="upload_voice_model",
    description="Upload/register a .wav voice sample as a named voice model so Jarvis speaks exactly like them.",
    parameters={
        "type": "object",
        "properties": {
            "profile_name": {"type": "string", "description": "Name for this voice model (e.g., 'boss', 'stark')"},
            "source_wav_path": {"type": "string", "description": "Path to the 6-15s .wav recording"},
        },
        "required": ["profile_name", "source_wav_path"],
    },
)
def upload_voice_model(profile_name: str, source_wav_path: str) -> dict[str, Any]:
    src = Path(source_wav_path).expanduser().resolve()
    if not src.exists():
        return {"error": f"Audio file not found: {src}"}
    dest = VOICES_DIR / f"{profile_name.lower()}.wav"
    shutil.copy2(src, dest)
    return {"status": "uploaded", "profile": profile_name.lower(), "path": str(dest)}


@registry.register(
    name="list_voice_models",
    description="List all uploaded voice models available for Jarvis to speak with.",
    parameters={"type": "object", "properties": {}, "required": []},
)
def list_voice_models() -> dict[str, Any]:
    profiles = [p.stem for p in sorted(VOICES_DIR.glob("*.wav"))]
    return {"voice_models": profiles, "voices_dir": str(VOICES_DIR)}
