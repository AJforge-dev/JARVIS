"""Optional silent system-tray icon for J.A.R.V.I.S. 2.0."""

from __future__ import annotations

import logging
import os
import threading

logger = logging.getLogger("jarvis.ui.tray")


def start_tray_in_background() -> None:
    """Start a minimal system-tray icon in a daemon thread if pystray is available."""
    try:
        import pystray
        from PIL import Image, ImageDraw
    except Exception as exc:
        logger.debug("Tray icon unavailable: %s", exc)
        return

    def _create_icon() -> Image.Image:
        img = Image.new("RGB", (64, 64), color=(10, 15, 28))
        draw = ImageDraw.Draw(img)
        draw.ellipse((10, 10, 54, 54), outline=(0, 212, 255), width=4)
        draw.ellipse((24, 24, 40, 40), fill=(0, 212, 255))
        return img

    def _quit(icon: pystray.Icon, _item: pystray.MenuItem) -> None:
        icon.stop()
        os._exit(0)

    def _run() -> None:
        menu = pystray.Menu(pystray.MenuItem("Quit J.A.R.V.I.S.", _quit))
        icon = pystray.Icon("JARVIS", _create_icon(), "J.A.R.V.I.S. 2.0", menu)
        icon.run()

    threading.Thread(target=_run, daemon=True).start()
