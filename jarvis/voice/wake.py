"""Low-CPU neural wake-word detection using openWakeWord."""

from __future__ import annotations

import logging
import numpy as np

logger = logging.getLogger("jarvis.voice.wake")


class WakeWordDetector:
    def __init__(self, wake_word: str = "hey_jarvis", threshold: float = 0.5) -> None:
        self.wake_word = wake_word
        self.threshold = threshold
        self._model = None
        try:
            from openwakeword.model import Model

            self._model = Model(wakeword_models=[wake_word], inference_framework="onnx")
            logger.info("Loaded openWakeWord model: %s", wake_word)
        except Exception as exc:
            logger.warning("openWakeWord unavailable (%s); falling back to hotkey/text.", exc)

    @property
    def available(self) -> bool:
        return self._model is not None

    def process_frame(self, pcm_int16: np.ndarray) -> bool:
        if self._model is None:
            return False
        prediction = self._model.predict(pcm_int16)
        score = float(prediction.get(self.wake_word, 0.0))
        if score >= self.threshold:
            self._model.reset()
            return True
        return False
