"""The game window."""

from __future__ import annotations

import pygame

from .. import config, web


class Display:
    """Owns the 640x480 window surface. Always draw to :attr:`surface`."""

    def __init__(self, fullscreen: bool) -> None:
        self.fullscreen = fullscreen
        self.surface = self._create(fullscreen)

    @staticmethod
    def _create(fullscreen: bool) -> pygame.Surface:
        if web.IS_WEB:
            surface = pygame.display.set_mode(config.SCREEN_SIZE)
            web.fit_canvas()
            return surface
        flags = pygame.FULLSCREEN if fullscreen else 0
        return pygame.display.set_mode(config.SCREEN_SIZE, flags)

    def set_fullscreen(self, enabled: bool) -> None:
        if enabled == self.fullscreen:
            return
        self.fullscreen = enabled
        if web.IS_WEB:
            web.set_fullscreen(enabled)
        else:
            self.surface = self._create(enabled)

    def present(self) -> None:
        pygame.display.flip()
