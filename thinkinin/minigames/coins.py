"""Coins: add up the value of the coins on the board."""

from __future__ import annotations

from typing import ClassVar

import pygame

from .. import config
from ..engine.graphics import Sprite
from ..engine.scene import Context
from .base import HudField, HudLayout, KeypadMiniGame
from .money import coin_grid


class Coins(KeypadMiniGame):
    key = "coins"
    exam_target = 15
    answer_max_length = 3
    answer_placeholder = "?"
    background = config.BOARD_TOP
    background_center = config.BOARD_TOP_CENTER
    hud_layout = HudLayout(
        score=HudField("hud.score", (100, 25), (170, 85)),
        time=HudField("hud.time", (450, 25), (495, 85)),
    )
    RESULT_FIELD = HudField("hud.result", (270, 25), (335, 85))

    ROWS = 2
    ORIGIN = (140, 118)
    # Coins per row change when the score reaches exactly these values.
    COLUMNS_AT_SCORE: ClassVar[dict[int, int]] = {3: 2, 5: 3, 8: 4, 11: 5, 14: 6}

    def __init__(self, ctx: Context) -> None:
        super().__init__(ctx)
        self.frame = Sprite("monedas/cuadrado2.png", center=(config.SCREEN_WIDTH // 2, 180))
        self.columns = 1
        self.new_question()

    def new_question(self) -> None:
        self.answer.clear()
        if self.score <= 2:
            self.columns = 1
        else:
            self.columns = self.COLUMNS_AT_SCORE.get(self.score, self.columns)
        self.coins, self.total = coin_grid(self.ROWS, self.columns, self.ORIGIN)

    def expected_answer(self) -> str:
        return str(self.total)

    def draw_game(self, surface: pygame.Surface) -> None:
        self.frame.draw(surface)
        if self.started:
            for coin in self.coins:
                coin.draw(surface)

    def draw_hud(self, surface: pygame.Surface) -> None:
        super().draw_hud(surface)
        self.draw_hud_field(surface, self.RESULT_FIELD, self.answer.display)
