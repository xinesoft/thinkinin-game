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
from .base import HudField, HudLayout, MiniGame

COIN_VALUES = (1, 5, 10, 50)
COIN_STEP = 61


@cache
def coin_image(value: int) -> pygame.Surface:
    """The coin with its background made transparent.

    The background is keyed from the corner pixel because the GIFs are not
    all pure white (the 10 coin's is (254, 255, 252)).
    """
    surface = assets.image(f"monedas/{value}.gif")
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
    hud_layout = HudLayout(
        score=HudField("hud.score_wide", (85, 40), (263, 66)),
        time=HudField("hud.time_wide", (383, 40), (520, 66)),
    )

    COINS_PER_ROW = 3
    LEFT_ORIGIN = (89, 109)
    RIGHT_ORIGIN = (config.SCREEN_WIDTH - 92 - COIN_STEP * 3, 109)
    # Rows per group change when the score reaches exactly these values.
    ROWS_AT_SCORE: ClassVar[dict[int, int]] = {3: 3, 7: 4, 10: 5}

    def __init__(self, ctx: Context) -> None:
        super().__init__(ctx)
        self.left_box = Button(ctx, "monedas/cuadrado.png", center=(183, 263))
        self.right_box = Button(ctx, "monedas/cuadrado.png", center=(457, 263))
        self.rows = 2
        self.new_question()

    def new_question(self) -> None:
        if self.score <= 2:
            self.rows = 2
        else:
            self.rows = self.ROWS_AT_SCORE.get(self.score, self.rows)
        self.left_coins, self.left_total = coin_grid(
            self.rows, self.COINS_PER_ROW, self.LEFT_ORIGIN
        )
        self.right_coins, self.right_total = coin_grid(
            self.rows, self.COINS_PER_ROW, self.RIGHT_ORIGIN
        )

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
