"""Coins: add up the value of the coins on the board."""

from __future__ import annotations

from typing import ClassVar

import pygame

from .. import config
from ..engine.graphics import Sprite, Text
from ..engine.scene import Context
from .base import KeypadMiniGame
from .money import coin_grid


class Coins(KeypadMiniGame):
    key = "coins"
    exam_target = 15
    answer_max_length = 3
    answer_placeholder = "?"

    ROWS = 2
    TRAY_CENTER = (config.CENTER_X, 300)
    COIN_INSET = (18, 8)  # from the tray's top-left corner
    ANSWER_CENTER = (config.CENTER_X, 425)
    # Coins per row change when the score reaches exactly these values.
    COLUMNS_AT_SCORE: ClassVar[dict[int, int]] = {3: 2, 5: 3, 8: 4, 11: 5, 14: 6}

    def __init__(self, ctx: Context) -> None:
        super().__init__(ctx)
        self.frame = Sprite("coins/tray_wide.png", center=self.TRAY_CENTER)
        self.chalk = Text(config.CHALK_FONT, 56, config.WHITE)
        self.columns = 1
        self.new_question()

    def new_question(self) -> None:
        self.answer.clear()
        if self.score <= 2:
            self.columns = 1
        else:
            self.columns = self.COLUMNS_AT_SCORE.get(self.score, self.columns)
        left, top = self.frame.rect.topleft
        origin = (left + self.COIN_INSET[0], top + self.COIN_INSET[1])
        self.coins, self.total = coin_grid(self.ROWS, self.columns, origin)

    def expected_answer(self) -> str:
        return str(self.total)

    def draw_game(self, surface: pygame.Surface) -> None:
        self.frame.draw(surface)
        if self.started:
            for coin in self.coins:
                coin.draw(surface)
            self.chalk.draw(surface, self.answer.display, self.ANSWER_CENTER, centered=True)
