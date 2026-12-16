"""Money: choose which of two groups of coins is worth more."""

from __future__ import annotations

import random
from functools import cache
from typing import ClassVar

import pygame

from .. import config
from ..engine import assets
from ..engine.graphics import Point, Sprite
from ..engine.scene import Context
from ..engine.ui import Button
from .base import MiniGame

COIN_VALUES = (1, 5, 10, 50)
COIN_STEP = 61


@cache
def coin_image(value: int) -> pygame.Surface:
    """The coin with its background made transparent.

    The background is keyed from the corner pixel because the GIFs are not
    all pure white (the 10 coin's is (254, 255, 252)).
    """
    surface = assets.image(f"coins/{value}.gif")
    surface.set_colorkey(surface.get_at((0, 0)))
    return surface


def coin_sprite(value: int, topleft: Point) -> Sprite:
    return Sprite(coin_image(value), topleft=topleft)


def coin_grid(rows: int, columns: int, origin: Point) -> tuple[list[Sprite], int]:
    """Lay out random coins and return them with their total value."""
    coins: list[Sprite] = []
    total = 0
    for row in range(rows):
        for column in range(columns):
            value = random.choice(COIN_VALUES)
            total += value
            coins.append(
                coin_sprite(value, (origin[0] + column * COIN_STEP, origin[1] + row * COIN_STEP))
            )
    return coins, total


class Money(MiniGame):
    key = "money"
    exam_target = 50

    COINS_PER_ROW = 3
    # The two trays side by side, coins inset 10 px from each tray's corner.
    LEFT_TRAY_CENTER = (128, 470)
    RIGHT_TRAY_CENTER = (352, 470)
    COIN_INSET = (10, 10)
    # Rows per group change when the score reaches exactly these values.
    ROWS_AT_SCORE: ClassVar[dict[int, int]] = {3: 3, 7: 4, 10: 5}

    def __init__(self, ctx: Context) -> None:
        super().__init__(ctx)
        self.left_box = Button(ctx, "coins/tray.png", center=self.LEFT_TRAY_CENTER)
        self.right_box = Button(ctx, "coins/tray.png", center=self.RIGHT_TRAY_CENTER)
        self.rows = 2
        self.new_question()

    def new_question(self) -> None:
        if self.score <= 2:
            self.rows = 2
        else:
            self.rows = self.ROWS_AT_SCORE.get(self.score, self.rows)
        self.left_coins, self.left_total = coin_grid(
            self.rows, self.COINS_PER_ROW, self._coin_origin(self.left_box)
        )
        self.right_coins, self.right_total = coin_grid(
            self.rows, self.COINS_PER_ROW, self._coin_origin(self.right_box)
        )

    def _coin_origin(self, tray: Button) -> tuple[int, int]:
        left, top = tray.normal.rect.topleft
        return left + self.COIN_INSET[0], top + self.COIN_INSET[1]

    def on_event(self, event: pygame.event.Event) -> None:
        if self.left_box.clicked(event):
            correct = self.left_total > self.right_total
        elif self.right_box.clicked(event):
            correct = self.right_total > self.left_total
        else:
            return
        self.ctx.audio.play(config.SOUND_CLICK)
        self.reward(correct)
        self.new_question()

    def on_update(self) -> None:
        self.left_box.update()
        self.right_box.update()

    def draw_game(self, surface: pygame.Surface) -> None:
        self.left_box.draw(surface)
        self.right_box.draw(surface)
        if self.started:
            for coin in (*self.left_coins, *self.right_coins):
                coin.draw(surface)
