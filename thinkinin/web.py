"""Browser support for the WebAssembly build made with pygbag.

In the browser, Python runs under Emscripten (``sys.platform == "emscripten"``)
and pygbag exposes the JavaScript ``window`` object as ``platform.window``.
Everything here is a no-op on the desktop.
"""

from __future__ import annotations

import logging
import sys
from typing import Any

log = logging.getLogger(__name__)

IS_WEB = sys.platform == "emscripten"


def _window() -> Any:
    import platform  # pygbag replaces this module and adds the JS `window`

    return platform.window  # type: ignore[attr-defined]


def storage_get(key: str) -> str | None:
    """Read a value from the browser's localStorage."""
    try:
        value = _window().localStorage.getItem(key)
    except Exception as error:  # JS errors surface as generic exceptions
        log.warning("localStorage unavailable: %s", error)
        return None
    return None if value is None else str(value)


def storage_set(key: str, value: str) -> None:
    """Write a value to the browser's localStorage."""
    try:
        _window().localStorage.setItem(key, value)
    except Exception as error:
        log.warning("Could not write localStorage: %s", error)


def is_touch_device() -> bool:
    """Whether the main pointer is a finger (phones and tablets)."""
    try:
        return bool(_window().matchMedia("(pointer: coarse)").matches)
    except Exception:
        return False


def page_title() -> str | None:
    try:
        return str(_window().document.title)
    except Exception:
        return None


def browser_prefers_spanish() -> bool:
    """Whether the browser's preferred language is Spanish."""
    try:
        return str(_window().navigator.language).lower().startswith("es")
    except Exception:
        return False


def fit_canvas() -> None:
    """Re-fit the page canvas to the window after the display mode changes.

    pygbag sizes the canvas once at page load, before the game has set its
    resolution, which leaves the picture stretched to a square.
    """
    try:
        _window().window_resize()
    except Exception as error:
        log.warning("Could not resize canvas: %s", error)


def set_fullscreen(enabled: bool) -> None:
    """Enter or leave browser fullscreen for the page."""
    try:
        document = _window().document
        if enabled:
            document.documentElement.requestFullscreen()
        elif document.fullscreenElement:
            document.exitFullscreen()
    except Exception as error:
        log.warning("Fullscreen request failed: %s", error)
