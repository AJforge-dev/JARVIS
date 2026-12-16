"""Cross-platform Text-to-Speech with Voice Cloning (XTTS-v2) + Piper/Edge/pyttsx3 fallbacks."""

from __future__ import annotations

import asyncio
import logging
import subprocess
import tempfile
from pathlib import Path

logger = logging.getLogger("jarvis.voice.tts")


class JarvisTTS:
    def __init__(
        self,
        engine: str = "xtts",
        clone_sample_path: str = "voice_sample.wav",
        piper_voice: str = "en_GB-alan-medium",
        edge_voice: str = "en-GB-RyanNeural",
    ) -> None:
        self.engine = engine
        self.clone_sample_path = clone_sample_path
        self.piper_voice = piper_voice
        self.edge_voice = edge_voice
        self._xtts_model = None

    async def speak(self, text: str) -> None:
        if not text:
            return
        if self.engine == "xtts" and await self._speak_xtts(text):
            return
        if self.engine == "edge" and await self._speak_edge(text):
            return
        if await self._speak_piper(text):
            return
        self._speak_pyttsx3(text)

    async def _speak_xtts(self, text: str) -> bool:
        """Clone the user's voice locally using Coqui XTTS-v2 and a 6-15s reference WAV."""
        sample = Path(self.clone_sample_path).expanduser()
        if not sample.exists():
            logger.debug("Voice clone sample not found at %s; falling back.", sample)
            return False
        try:
            import sounddevice as sd
            import soundfile as sf
            from TTS.api import TTS

            if self._xtts_model is None:
                self._xtts_model = TTS("tts_models/multilingual/multi-dataset/xtts_v2")

            with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as tmp:
                out_path = Path(tmp.name)

            await asyncio.to_thread(
                self._xtts_model.tts_to_file,
                text=text,
                speaker_wav=str(sample),
                language="en",
                file_path=str(out_path),
            )
            data, sr = sf.read(str(out_path), dtype="float32")
            sd.play(data, sr)
            sd.wait()
            out_path.unlink(missing_ok=True)
            return True
        except Exception as exc:
            logger.debug("XTTS voice clone fallback: %s", exc)
            return False

    async def _speak_piper(self, text: str) -> bool:
        try:
            import sounddevice as sd
            import soundfile as sf
        except Exception:
            return False

        try:
            with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as tmp:
                wav_path = Path(tmp.name)
            proc = await asyncio.create_subprocess_exec(
                "piper",
                "--model",
                self.piper_voice,
                "--output_file",
                str(wav_path),
                stdin=asyncio.subprocess.PIPE,
                stdout=asyncio.subprocess.DEVNULL,
                stderr=asyncio.subprocess.DEVNULL,
            )
            await proc.communicate(input=text.encode("utf-8"))
            if proc.returncode == 0 and wav_path.exists():
                data, sr = sf.read(str(wav_path), dtype="float32")
                sd.play(data, sr)
                sd.wait()
                wav_path.unlink(missing_ok=True)
                return True
        except Exception as exc:
            logger.debug("Piper TTS fallback: %s", exc)
        return False

    async def _speak_edge(self, text: str) -> bool:
        try:
            import edge_tts

            with tempfile.NamedTemporaryFile(suffix=".mp3", delete=False) as tmp:
                mp3_path = Path(tmp.name)
            communicate = edge_tts.Communicate(text, self.edge_voice)
            await communicate.save(str(mp3_path))
            for player in (["afplay", str(mp3_path)], ["ffplay", "-nodisp", "-autoexit", str(mp3_path)]):
                try:
                    subprocess.run(player, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=True)
                    mp3_path.unlink(missing_ok=True)
                    return True
                except FileNotFoundError:
                    continue
        except Exception as exc:
            logger.debug("Edge TTS fallback: %s", exc)
        return False

    def _speak_pyttsx3(self, text: str) -> None:
        try:
            import pyttsx3

            eng = pyttsx3.init()
            eng.say(text)
            eng.runAndWait()
        except Exception as exc:
            logger.error("All TTS engines failed: %s", exc)
