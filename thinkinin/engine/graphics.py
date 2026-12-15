"""Sprites, animations and text rendering."""

from __future__ import annotations

from collections.abc import Sequence

import pygame

from .. import config
from . import assets

Point = tuple[float, float]


class Sprite:
    """An image placed by its center or top-left corner.

    ``home`` remembers the original top-left so the sprite can be nudged
    (e.g. lifted on hover) and returned to its place.
    """

    def __init__(
        self,
        image: pygame.Surface | str,
        *,
        center: Point | None = None,
        topleft: Point | None = None,
    ) -> None:
        self.image = assets.image(image) if isinstance(image, str) else image
        self.rect = self.image.get_rect()
        if center is not None:
            self.rect.center = (round(center[0]), round(center[1]))
        elif topleft is not None:
            self.rect.topleft = (round(topleft[0]), round(topleft[1]))
        self.home = self.rect.topleft

    def move_home(self, topleft: Point) -> None:
        self.rect.topleft = (round(topleft[0]), round(topleft[1]))
        self.home = self.rect.topleft

    def nudge_y(self, dy: int) -> None:
        """Offset vertically from the home position."""
        self.rect.topleft = (self.home[0], self.home[1] + dy)

    def contains(self, point: tuple[int, int]) -> bool:
        return self.rect.collidepoint(point)

    def draw(self, surface: pygame.Surface) -> None:
        surface.blit(self.image, self.rect)


class Animation:
    """A looping frame animation drawn at a fixed top-left position."""

    def __init__(self, frames: Sequence[str], frame_ms: int, topleft: Point) -> None:
        self.frames = [assets.image(name) for name in frames]
        self.frame_ms = frame_ms
        self.topleft = topleft
        self.index = 0
        self.last_switch = pygame.time.get_ticks()

    def draw(self, surface: pygame.Surface) -> None:
        now = pygame.time.get_ticks()
        if now - self.last_switch >= self.frame_ms:
            self.last_switch = now
            self.index = (self.index + 1) % len(self.frames)
        surface.blit(self.frames[self.index], self.topleft)


class Text:
    """Renders text with a given font, size and color."""

    def __init__(self, font_name: str, size: int, color: assets.Color = config.BLACK) -> None:
        self.font = assets.font(font_name, size)
        self.color = color

    def draw(
        self,
        surface: pygame.Surface,
        value: object,
        pos: Point,
        *,
        centered: bool = False,
    ) -> None:
        rendered = self.font.render(str(value), True, self.color)
        rect = rendered.get_rect()
        position = (round(pos[0]), round(pos[1]))
        if centered:
            rect.center = position
        else:
            rect.topleft = position
        surface.blit(rendered, rect)
