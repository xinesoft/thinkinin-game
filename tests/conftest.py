from __future__ import annotations

import os

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

import pygame
import pytest

from thinkinin import config
from thinkinin.engine import assets
from thinkinin.engine.audio import Audio
from thinkinin.engine.display import Display
from thinkinin.engine.scene import Context, Cursor
from thinkinin.minigames.money import coin_image
from thinkinin.save import SaveData


@pytest.fixture
def ctx(tmp_path):
    pygame.mixer.pre_init(config.MIXER_FREQUENCY, config.MIXER_SIZE, config.MIXER_CHANNELS)
    pygame.init()
    save = SaveData.load(tmp_path / "save.json")
    context = Context(
        display=Display(fullscreen=False),
        audio=Audio(save.settings.volume),
        save=save,
        cursor=Cursor(),
    )
    yield context
    for loader in (assets.image, assets.font, assets.sound, coin_image):
        loader.cache_clear()
    pygame.quit()
