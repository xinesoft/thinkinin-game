"""Reusable UI widgets: buttons, typewriter text and the snail mascot."""

from __future__ import annotations

import pygame

from .. import config
from . import assets
from .board import board_surface
from .graphics import Animation, Point, Sprite, Text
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
        scale: float = 1.0,
    ) -> None:
        self.ctx = ctx
        self.normal = Sprite(normal, center=center, topleft=topleft, scale=scale)
        self.highlight = (
            Sprite(highlight, center=center, topleft=topleft, scale=scale) if highlight else None
        )
        self.hovered = False

    def update(self, enabled: bool = True) -> None:
        """Refresh the hover state; call once per frame."""
        was_hovered = self.hovered
        # On a touchscreen the "mouse" stays where the last tap was, so there is no hover.
        self.hovered = (
            enabled and not self.ctx.using_touch and self.normal.contains(pygame.mouse.get_pos())
        )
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
    """The snail guide, which talks while it has something to say."""

    FRAME_MS = 200
    # Bottom-right of the board, with its speech bubble above and to the left.
    POSITION = (205, 745)

    def __init__(self, position: Point = POSITION) -> None:
        self.idle = Animation([f"mascot/idle/{n}.png" for n in range(11)], self.FRAME_MS, position)
        self.talking = Animation(
            [f"mascot/talking/{n}.png" for n in range(13)], self.FRAME_MS, position
        )

    def draw(self, surface: pygame.Surface, talking: bool) -> None:
        (self.talking if talking else self.idle).draw(surface)


class SpeechBubble:
    """The translucent bubble the snail's hints are written in."""

    TOPLEFT = (40, 625)
    PADDING = 16

    def __init__(self, topleft: Point = TOPLEFT) -> None:
        self.sprite = Sprite(assets.image("common/speech_bubble.png", alpha=175), topleft=topleft)
        self.text = Text(config.UI_FONT, 16, config.WHITE)

    def draw(self, surface: pygame.Surface, message: str = "") -> None:
        self.sprite.draw(surface)
        if message:
            rect = self.sprite.rect.inflate(-2 * self.PADDING, -2 * self.PADDING)
            self.text.draw_wrapped(surface, message, rect.centerx, rect.top, rect.width)


def board_background(size: tuple[int, int] = config.FULL_BOARD_SIZE) -> Sprite:
    """A blackboard; by default the full-screen one used by menus and most games."""
    center = config.SCREEN_CENTER if size == config.FULL_BOARD_SIZE else config.TOP_BOARD_CENTER
    return Sprite(board_surface(size), center=center)
