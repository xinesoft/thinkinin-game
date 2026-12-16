"""Game bootstrap: set up pygame, then play intro, menu and credits.

:func:`main` is the desktop entry point. The browser build (``web/main.py``)
awaits :func:`run_game` directly.
"""

from __future__ import annotations

import asyncio
import logging

import pygame

from . import config, web
from .engine import assets
from .engine.audio import Audio
from .engine.display import Display
from .engine.scene import Context, Cursor, QuitGame
from .save import SaveData
from .scenes.menu import MenuScene
from .scenes.splash import IntroScene, play_credits


def _set_window_icon() -> None:
    icon = pygame.image.load(assets.image_path(config.WINDOW_ICON))
    icon.set_colorkey(config.COLORKEY_WHITE)
    pygame.display.set_icon(icon)


def create_context() -> Context:
    pygame.mixer.pre_init(
        config.MIXER_FREQUENCY, config.MIXER_SIZE, config.MIXER_CHANNELS, config.MIXER_BUFFER
    )
    pygame.init()
    if web.IS_WEB:
        # The caption becomes the browser tab title; keep the page's own.
        pygame.display.set_caption(web.page_title() or config.WINDOW_TITLE)
    else:
        pygame.display.set_caption(config.WINDOW_TITLE)
        _set_window_icon()

    save = SaveData.load()
    display = Display(save.settings.fullscreen)
    pygame.mouse.set_visible(False)
    return Context(
        display=display,
        audio=Audio(save.settings.volume),
        save=save,
        cursor=Cursor(),
        using_touch=web.IS_WEB and web.is_touch_device(),
    )


async def run_game() -> None:
    """Play the whole game. In the browser it starts over after the credits."""
    ctx = create_context()
    try:
        while True:
            await IntroScene(ctx).run()
            await MenuScene(ctx).run()
            await play_credits(ctx)
            if not web.IS_WEB:
                break
    except QuitGame:
        pass
    finally:
        pygame.quit()


def main() -> None:
    logging.basicConfig(level=logging.INFO, format="%(levelname)s: %(message)s")
    asyncio.run(run_game())
