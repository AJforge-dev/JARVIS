"""Offline high-precision Speech-to-Text using faster-whisper."""

from __future__ import annotations

import logging
import numpy as np

logger = logging.getLogger("jarvis.voice.stt")


class OfflineSTT:
    def __init__(self, model_size: str = "base.en", device: str = "auto") -> None:
        self.model_size = model_size
        self.device = device
        self._model = None
        try:
            from faster_whisper import WhisperModel

            self._model = WhisperModel(model_size, device=device, compute_type="int8")
            logger.info("Loaded faster-whisper (%s on %s)", model_size, device)
        except Exception as exc:
            logger.warning("faster-whisper unavailable (%s).", exc)

    def transcribe(self, audio_float32: np.ndarray, sample_rate: int = 16000) -> str:
        if self._model is None:
            return ""
        segments, _ = self._model.transcribe(
            audio_float32,
            beam_size=1,
            language="en",
            vad_filter=True,
        )
        return " ".join(seg.text.strip() for seg in segments).strip()
