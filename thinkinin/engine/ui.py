"""Reusable UI widgets: buttons, typewriter text and the snail mascot."""

from __future__ import annotations

import pygame

from .. import config
from . import assets
from .graphics import Animation, Point, Sprite
from .scene import Context


def is_left_click(event: pygame.event.Event) -> bool:
    return event.type == pygame.MOUSEBUTTONDOWN and event.button == 1


class Button:
    """An image button that shows a highlight image and plays a sound on hover."""

    def __init__(
        self,
        ctx: Context,
        normal: str,
        highlight: str | None = None,
        *,
        center: Point | None = None,
        topleft: Point | None = None,
    ) -> None:
        self.ctx = ctx
        self.normal = Sprite(normal, center=center, topleft=topleft)
        self.highlight = Sprite(highlight, center=center, topleft=topleft) if highlight else None
        self.hovered = False

    def update(self, enabled: bool = True) -> None:
        """Refresh the hover state; call once per frame."""
        was_hovered = self.hovered
        self.hovered = enabled and self.normal.contains(pygame.mouse.get_pos())
        if self.hovered and not was_hovered:
            self.ctx.audio.play(config.SOUND_HOVER)

    def clicked(self, event: pygame.event.Event) -> bool:
        return is_left_click(event) and self.normal.contains(event.pos)

    def pressed(self, event: pygame.event.Event) -> bool:
        """True for a click with any mouse button."""
        return event.type == pygame.MOUSEBUTTONDOWN and self.normal.contains(event.pos)

    def draw(self, surface: pygame.Surface) -> None:
        sprite = self.highlight if self.hovered and self.highlight else self.normal
        sprite.draw(surface)


class Typewriter:
    """Reveals a string one character per frame."""

    def __init__(self, text: str = "") -> None:
        self.text = text
        self.count = 0

    def reset(self, text: str | None = None) -> None:
        if text is not None:
            self.text = text
        self.count = 0

    def next_frame(self) -> str:
        visible = self.text[: self.count]
        if self.count < len(self.text):
            self.count += 1
        return visible


class Mascot:
    """The snail guide, which talks while the player hovers an option it describes."""

    POSITION = (300, 275)
    FRAME_MS = 200

    def __init__(self) -> None:
        self.idle = Animation(
            [f"mascot/idle/{n}.png" for n in range(11)], self.FRAME_MS, self.POSITION
        )
        self.talking = Animation(
            [f"mascot/talking/{n}.png" for n in range(13)], self.FRAME_MS, self.POSITION
        )

    def draw(self, surface: pygame.Surface, talking: bool) -> None:
        (self.talking if talking else self.idle).draw(surface)


def speech_bubble() -> Sprite:
    """The translucent bubble the mascot's hints are written in."""
    return Sprite(assets.image("common/speech_bubble.png", alpha=175), topleft=(300, 175))


def board_background() -> Sprite:
    """The full-screen blackboard used by menus and several mini-games."""
    return Sprite(config.BOARD_FULL, center=config.SCREEN_CENTER)
