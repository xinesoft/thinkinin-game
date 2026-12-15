"""Sound effects and music with a shared volume setting."""

from __future__ import annotations

import random

import pygame

from .. import config
from . import assets


class Audio:
    def __init__(self, volume: int) -> None:
        self._volume = 0
        self.volume = volume

    @property
    def volume(self) -> int:
        """Volume as a percentage (0-100)."""
        return self._volume

    @volume.setter
    def volume(self, value: int) -> None:
        self._volume = max(0, min(100, value))
        pygame.mixer.music.set_volume(self._volume / 100)

    def play(self, name: str, loops: int = 0) -> None:
        sound = assets.sound(name)
        sound.set_volume(self._volume / 100)
        sound.play(loops)

    def stop(self, name: str) -> None:
        assets.sound(name).stop()

    def fadeout(self, name: str, ms: int) -> None:
        assets.sound(name).fadeout(ms)

    # Menu theme: looped as a sound so it can fade independently of game music.

    def play_menu_theme(self) -> None:
        self.stop(config.MENU_THEME)
        self.play(config.MENU_THEME, loops=-1)

    def fade_menu_theme(self) -> None:
        self.fadeout(config.MENU_THEME, config.MENU_FADE_MS)

    # Game music: streamed.

    def load_random_game_music(self) -> None:
        pygame.mixer.music.load(assets.audio_path(random.choice(config.GAME_THEMES)))

    def play_music(self) -> None:
        pygame.mixer.music.play(-1)

    def stop_music(self) -> None:
        pygame.mixer.music.stop()
