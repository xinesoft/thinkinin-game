"""Game bootstrap: set up pygame, then play intro, menu and credits."""

from __future__ import annotations

import logging

import pygame

from . import config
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
    pygame.display.set_caption(config.WINDOW_TITLE)
    _set_window_icon()

    save = SaveData.load()
    display = Display(save.settings.fullscreen)
    pygame.mouse.set_visible(False)
    return Context(display=display, audio=Audio(save.settings.volume), save=save, cursor=Cursor())


def main() -> None:
    logging.basicConfig(level=logging.INFO, format="%(levelname)s: %(message)s")
    ctx = create_context()
    try:
        IntroScene(ctx).run()
        MenuScene(ctx).run()
        play_credits(ctx)
    except QuitGame:
        pass
    finally:
        pygame.quit()
