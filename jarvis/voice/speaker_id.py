"""Speaker Verification (Voice Biometrics) — only responds to the Boss's enrolled voice."""

from __future__ import annotations

import logging
from pathlib import Path

import numpy as np

logger = logging.getLogger("jarvis.voice.speaker_id")


class SpeakerVerifier:
    def __init__(self, enrolled_wav: str = "voice_sample.wav", threshold: float = 0.75) -> None:
        self.enrolled_wav = Path(enrolled_wav).expanduser()
        self.threshold = threshold
        self._encoder = None
        self._enrolled_embed: np.ndarray | None = None
        self._load()

    def _load(self) -> None:
        if not self.enrolled_wav.exists():
            logger.info("No enrolled voice at %s; speaker verification bypassed.", self.enrolled_wav)
            return
        try:
            from resemblyzer import VoiceEncoder, preprocess_wav

            self._encoder = VoiceEncoder()
            wav = preprocess_wav(self.enrolled_wav)
            self._enrolled_embed = self._encoder.embed_utterance(wav)
            logger.info("Enrolled Boss voice biometrics from %s", self.enrolled_wav)
        except Exception as exc:
            logger.warning("Speaker verification unavailable (%s); bypassing.", exc)

    def is_boss(self, audio_float32: np.ndarray, sample_rate: int = 16000) -> bool:
        """Return True if audio matches the enrolled Boss voice (or if not enrolled)."""
        if self._encoder is None or self._enrolled_embed is None:
            return True
        try:
            from resemblyzer import preprocess_wav

            wav = preprocess_wav(audio_float32, source_sr=sample_rate)
            embed = self._encoder.embed_utterance(wav)
            similarity = float(np.dot(self._enrolled_embed, embed))
            logger.info("Speaker similarity: %.3f (threshold %.2f)", similarity, self.threshold)
            return similarity >= self.threshold
        except Exception as exc:
            logger.debug("Speaker check error: %s", exc)
            return True
