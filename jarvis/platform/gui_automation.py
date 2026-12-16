"""Cross-platform GUI & Screen Tapping Automation (mss + RapidOCR + PyAutoGUI)."""

from __future__ import annotations

from typing import Any

import mss
import numpy as np
import pyautogui

from jarvis.core.tools import registry

pyautogui.FAILSAFE = True
pyautogui.PAUSE = 0.05

_ocr_engine = None


def _get_ocr():
    global _ocr_engine
    if _ocr_engine is None:
        from rapidocr_onnxruntime import RapidOCR

        _ocr_engine = RapidOCR()
    return _ocr_engine


@registry.register(
    name="find_text_on_screen",
    description="Take a screenshot and find on-screen text with its (x, y) center coordinates.",
    parameters={
        "type": "object",
        "properties": {"query": {"type": "string", "description": "Text to search for on screen"}},
        "required": ["query"],
    },
)
def find_text_on_screen(query: str) -> dict[str, Any]:
    with mss.mss() as sct:
        monitor = sct.monitors[1]
        img = np.array(sct.grab(monitor))[:, :, :3]
    ocr = _get_ocr()
    result, _ = ocr(img)
    matches = []
    if result:
        q = query.lower()
        for box, text, conf in result:
            if q in text.lower():
                xs = [pt[0] for pt in box]
                ys = [pt[1] for pt in box]
                matches.append(
                    {
                        "text": text,
                        "confidence": float(conf),
                        "x": int(sum(xs) / 4),
                        "y": int(sum(ys) / 4),
                    }
                )
    return {"matches": matches}


@registry.register(
    name="click_screen",
    description="Click at specific (x, y) coordinates on the screen.",
    parameters={
        "type": "object",
        "properties": {
            "x": {"type": "integer"},
            "y": {"type": "integer"},
            "clicks": {"type": "integer", "default": 1},
            "button": {"type": "string", "enum": ["left", "right"], "default": "left"},
        },
        "required": ["x", "y"],
    },
)
def click_screen(x: int, y: int, clicks: int = 1, button: str = "left") -> dict[str, Any]:
    pyautogui.click(x=x, y=y, clicks=clicks, button=button)
    return {"status": "clicked", "x": x, "y": y, "clicks": clicks, "button": button}


@registry.register(
    name="type_text",
    description="Type text into the currently focused window, optionally pressing Enter.",
    parameters={
        "type": "object",
        "properties": {
            "text": {"type": "string"},
            "press_enter": {"type": "boolean", "default": False},
        },
        "required": ["text"],
    },
)
def type_text(text: str, press_enter: bool = False) -> dict[str, Any]:
    pyautogui.write(text, interval=0.01)
    if press_enter:
        pyautogui.press("enter")
    return {"status": "typed", "length": len(text), "press_enter": press_enter}


@registry.register(
    name="press_hotkey",
    description="Press a keyboard shortcut (e.g., ['command', 'c'] or ['ctrl', 'v']).",
    parameters={
        "type": "object",
        "properties": {
            "keys": {"type": "array", "items": {"type": "string"}},
        },
        "required": ["keys"],
    },
)
def press_hotkey(keys: list[str]) -> dict[str, Any]:
    pyautogui.hotkey(*keys)
    return {"status": "hotkey_pressed", "keys": keys}
