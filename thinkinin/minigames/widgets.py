"""Widgets shared by the mini-games."""

from __future__ import annotations

import random
from collections.abc import Sequence

import pygame

from .. import config
from ..engine import assets
from ..engine.graphics import Point, Sprite
from ..engine.scene import Context
from ..engine.timer import Timer
from ..engine.ui import is_left_click

HOVER_LIFT = 2


class Countdown:
    """The 3-2-1 overlay shown before a round starts."""

    SECONDS = 3

    def __init__(self, ctx: Context) -> None:
        self.ctx = ctx
        overlay = pygame.transform.smoothscale(
            assets.image("countdown/overlay.png"), config.SCREEN_SIZE
        )
        self.overlay = Sprite(overlay, topleft=(0, 0))
        self.digits = {
            n: Sprite(f"countdown/{n}.png", center=config.SCREEN_CENTER, scale=1.5)
            for n in range(1, self.SECONDS + 1)
        }
        self.remaining = self.SECONDS
        self.timer = Timer(1000)

    def update(self) -> bool:
        """Advance the countdown. Returns True on the frame it reaches zero."""
        if self.remaining and self.timer.cycle():
            self.remaining -= 1
            if self.remaining == 0:
                self.ctx.audio.play(config.SOUND_COUNTDOWN)
                return True
        return False

    def draw(self, surface: pygame.Surface) -> None:
        if self.remaining:
            self.overlay.draw(surface)
            self.digits[self.remaining].draw(surface)


# --- Numeric keypad -------------------------------------------------------

CLEAR = "clear"
ENTER = "enter"
# Keypad layout, row by row. Each key's image is images/keypad/<key>.png.
KEYPAD_KEYS = ("1", "2", "3", "4", "5", "6", "7", "8", "9", "0", CLEAR, ENTER)

_KEY_BINDINGS: dict[int, str] = {
    **{getattr(pygame, f"K_{d}"): str(d) for d in range(10)},
    **{getattr(pygame, f"K_KP{d}"): str(d) for d in range(10)},
    pygame.K_RETURN: ENTER,
    pygame.K_KP_ENTER: ENTER,
    pygame.K_BACKSPACE: CLEAR,
    pygame.K_DELETE: CLEAR,
    pygame.K_KP_PERIOD: CLEAR,
}


class NumericKeypad:
    """On-screen 0-9 keypad with clear and enter keys, also driven by the keyboard.

    Sits below the top board, with keys enlarged for fingers.
    """

    COLUMNS = 3
    SCALE = 1.5
    STEP = (116, 86)
    FIRST_ROW_CENTER_Y = config.TOP_BOARD_SIZE[1] + 75

    def __init__(self, ctx: Context) -> None:
        self.ctx = ctx
        self.active = False
        self.buttons: dict[str, Sprite] = {}
        for index, key in enumerate(KEYPAD_KEYS):
            row, column = divmod(index, self.COLUMNS)
            center = (
                config.CENTER_X + (column - 1) * self.STEP[0],
                self.FIRST_ROW_CENTER_Y + row * self.STEP[1],
            )
            self.buttons[key] = Sprite(f"keypad/{key}.png", center=center, scale=self.SCALE)
        self.hovered: str | None = None

    def key_for_event(self, event: pygame.event.Event) -> str | None:
        """Return the keypad key a click or key press corresponds to, if any."""
        if is_left_click(event):
            return next((k for k, b in self.buttons.items() if b.contains(event.pos)), None)
        if event.type == pygame.KEYDOWN:
            return _KEY_BINDINGS.get(event.key)
        return None

    def update(self) -> None:
        if not self.active:
            return
        mouse = pygame.mouse.get_pos()
        hovered = None
        if not self.ctx.using_touch:
            hovered = next((k for k, b in self.buttons.items() if b.contains(mouse)), None)
        if hovered and hovered != self.hovered:
            self.ctx.audio.play(config.SOUND_HOVER)
        self.hovered = hovered

    def draw(self, surface: pygame.Surface) -> None:
        held_keys = pygame.key.get_pressed()
        held = {name for code, name in _KEY_BINDINGS.items() if held_keys[code]}
        mouse_down = pygame.mouse.get_pressed()[0]
        for key, button in self.buttons.items():
            offset = 0
            if self.active:
                if key == self.hovered and not mouse_down:
                    offset = -HOVER_LIFT
                if key in held:
                    offset = HOVER_LIFT
            button.nudge_y(offset)
            button.draw(surface)


class AnswerInput:
    """A typed numeric answer with a maximum length and a placeholder when empty."""

    def __init__(self, max_length: int, placeholder: str = "_") -> None:
        self.max_length = max_length
        self.placeholder = placeholder
        self.value = ""

    def clear(self) -> None:
        self.value = ""

    def press(self, key: str) -> bool:
        """Apply a keypad key. Returns True when the answer is submitted."""
        if key == ENTER:
            return True
        if key == CLEAR:
            self.clear()
        elif len(self.value) < self.max_length:
            self.value += key
        return False

    @property
    def display(self) -> str:
        return self.value or self.placeholder


# --- Sign pad -------------------------------------------------------------


class SignPad:
    """Four buttons for +, -, x and :, in a 2x2 grid."""

    IMAGES = ("plus", "minus", "multiply", "divide")
    SCALE = 1.7
    STEP = (140, 105)
    FIRST_ROW_CENTER_Y = 560

    def __init__(self) -> None:
        self.active = False
        self.buttons = []
        for index, name in enumerate(self.IMAGES):
            row, column = divmod(index, 2)
            center = (
                config.CENTER_X + (column - 0.5) * self.STEP[0],
                self.FIRST_ROW_CENTER_Y + row * self.STEP[1],
            )
            self.buttons.append(Sprite(f"signs/{name}.png", center=center, scale=self.SCALE))

    def sign_at(self, pos: tuple[int, int]) -> int | None:
        return next((i for i, b in enumerate(self.buttons) if b.contains(pos)), None)

    def draw(self, surface: pygame.Surface) -> None:
        mouse = pygame.mouse.get_pos()
        for button in self.buttons:
            button.nudge_y(-HOVER_LIFT if self.active and button.contains(mouse) else 0)
            button.draw(surface)


# --- Cards ----------------------------------------------------------------

CARD_FACES = 20
CARD_DECKS = 3
CARD_SCALE = 1.5  # 48x64 cards become 72x96
CARD_STEP = (88, 110)
CARD_BACK = "cards/back.png"


def random_deck() -> int:
    return random.randrange(CARD_DECKS)


def card_image(deck: int, face: int) -> str:
    return f"cards/deck_{deck}/{face}.png"


class Card:
    """A card on the table; lifts slightly while hovered."""

    def __init__(self, image: str, card_id: int) -> None:
        self.sprite = Sprite(image, scale=CARD_SCALE)
        self.id = card_id
        self.hovered = False

    def update_hover(self, ctx: Context, enabled: bool = True, sound: bool = True) -> None:
        was_hovered = self.hovered
        self.hovered = (
            enabled and not ctx.using_touch and self.sprite.contains(pygame.mouse.get_pos())
        )
        if sound and self.hovered and not was_hovered:
            ctx.audio.play(config.SOUND_HOVER)
        self.sprite.nudge_y(-HOVER_LIFT if self.hovered else 0)

    def contains(self, pos: tuple[int, int]) -> bool:
        return self.sprite.contains(pos)

    def draw(self, surface: pygame.Surface) -> None:
        self.sprite.draw(surface)


def layout_grid(sprites: Sequence[Sprite], columns: int, center: Point) -> None:
    """Arrange sprites row by row, ``columns`` per row, as a grid centered on ``center``."""
    rows = -(-len(sprites) // columns)
    for index, sprite in enumerate(sprites):
        row, column = divmod(index, columns)
        sprite.rect.center = (
            round(center[0] + (column - (columns - 1) / 2) * CARD_STEP[0]),
            round(center[1] + (row - (rows - 1) / 2) * CARD_STEP[1]),
        )
        sprite.home = sprite.rect.topleft
