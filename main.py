"""J.A.R.V.I.S. 2.0 — Headless Cross-Platform Daemon Entrypoint."""

from __future__ import annotations

import argparse
import asyncio
import logging
import sys

import numpy as np

from jarvis.config import load_config
from jarvis.core.brain import JarvisBrain
from jarvis.mesh.node import MeshNode
from jarvis.ui.command_center import start_command_center
from jarvis.voice.speaker_id import SpeakerVerifier
from jarvis.voice.stt import OfflineSTT
from jarvis.voice.tts import JarvisTTS
from jarvis.voice.wake import WakeWordDetector

# Register all built-in tools
import jarvis.core.guardian  # noqa: F401
import jarvis.core.memory  # noqa: F401
import jarvis.core.mission  # noqa: F401
import jarvis.platform.os_control  # noqa: F401
import jarvis.platform.gui_automation  # noqa: F401
import jarvis.handlers.career  # noqa: F401
import jarvis.handlers.gmail_inbox  # noqa: F401
import jarvis.handlers.smart_home  # noqa: F401
import jarvis.handlers.security  # noqa: F401
import jarvis.handlers.vault  # noqa: F401
import jarvis.handlers.vision_vlm  # noqa: F401
import jarvis.handlers.lab_3dprint  # noqa: F401
import jarvis.voice.profiles  # noqa: F401

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(name)s] %(levelname)s: %(message)s",
)
logger = logging.getLogger("jarvis.main")


async def voice_loop(
    brain: JarvisBrain,
    wake: WakeWordDetector,
    stt: OfflineSTT,
    tts: JarvisTTS,
    verifier: SpeakerVerifier,
    sr: int,
) -> None:
    if not wake.available:
        logger.info("Wake word unavailable; voice loop idle. Use --cli or Mesh.")
        return

    import sounddevice as sd

    chunk_samples = 1280  # 80ms @ 16kHz for openWakeWord
    logger.info("Listening silently for wake word '%s'...", wake.wake_word)

    while True:
        # Record 80ms frame
        frame = sd.rec(chunk_samples, samplerate=sr, channels=1, dtype="int16")
        sd.wait()
        if wake.process_frame(frame.flatten()):
            logger.info("Wake word detected! Recording command...")
            await tts.speak("Yes, sir?")
            cmd_audio = sd.rec(sr * 5, samplerate=sr, channels=1, dtype="float32")
            sd.wait()
            flat_audio = cmd_audio.flatten()
            if not verifier.is_boss(flat_audio, sr):
                logger.warning("Voice did not match Boss biometrics; ignoring command.")
                continue
            text = stt.transcribe(flat_audio, sr)
            if text:
                logger.info("Heard: %s", text)
                reply = await brain.think(text)
                await tts.speak(reply)
        await asyncio.sleep(0.01)


async def cli_loop(brain: JarvisBrain, tts: JarvisTTS, speak: bool = False) -> None:
    print("J.A.R.V.I.S. 2.0 (Monster Mode) — Type 'exit' to quit.")
    while True:
        try:
            user_input = await asyncio.to_thread(input, "You > ")
        except (EOFError, KeyboardInterrupt):
            break
        if user_input.strip().lower() in {"exit", "quit"}:
            break
        if not user_input.strip():
            continue
        reply = await brain.think(user_input)
        print(f"J.A.R.V.I.S. > {reply}")
        if speak:
            await tts.speak(reply)


async def main_async(args: argparse.Namespace) -> None:
    config = load_config()
    brain = JarvisBrain(config)
    mesh = MeshNode(config)
    tts = JarvisTTS(
        engine=config.voice.tts_engine,
        piper_voice=config.voice.piper_voice,
        edge_voice=config.voice.edge_voice,
    )

    tasks = [asyncio.create_task(mesh.start_server())]
    start_command_center(8000)

    if args.cli:
        tasks.append(asyncio.create_task(cli_loop(brain, tts, speak=args.speak)))
    else:
        wake = WakeWordDetector(config.wake_word, config.wake_threshold)
        stt = OfflineSTT(config.voice.stt_model, config.voice.stt_device)
        verifier = SpeakerVerifier("voice_sample.wav")
        tasks.append(asyncio.create_task(voice_loop(brain, wake, stt, tts, verifier, config.voice.sample_rate)))

    await asyncio.gather(*tasks)


def run_doctor() -> int:
    import importlib.util
    import platform
    import shutil
    import urllib.request

    print(f"J.A.R.V.I.S. Doctor — Python {platform.python_version()} on {platform.system()}")
    for mod in ("pydantic", "dotenv", "psutil", "websockets", "httpx", "openai", "numpy", "faster_whisper", "openwakeword", "mss", "pyautogui"):
        status = "OK" if importlib.util.find_spec(mod) else "MISSING"
        print(f"  [{status}] {mod}")
    try:
        urllib.request.urlopen("http://localhost:11434/api/tags", timeout=1)
        print("  [OK] Ollama local server reachable")
    except Exception:
        print("  [WARN] Ollama local server not reachable at localhost:11434")
    usage = shutil.disk_usage(".")
    print(f"  [OK] Free disk: {usage.free // (1024**3)} GB")
    return 0


def main() -> None:
    parser = argparse.ArgumentParser(description="J.A.R.V.I.S. 2.0 Cross-Platform Daemon")
    parser.add_argument("--cli", action="store_true", help="Run in interactive CLI mode")
    parser.add_argument("--speak", action="store_true", help="Speak replies in CLI mode")
    parser.add_argument("--doctor", action="store_true", help="Run system diagnostics")
    args = parser.parse_args()

    if args.doctor:
        sys.exit(run_doctor())

    try:
        asyncio.run(main_async(args))
    except KeyboardInterrupt:
        sys.exit(0)


if __name__ == "__main__":
    main()
