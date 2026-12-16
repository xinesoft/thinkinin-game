"""Logic: complete the number pyramid where each cell is the sum of the two above."""

from __future__ import annotations

import random

import pygame

from .. import config
from ..engine.graphics import Sprite, Text
from ..engine.scene import Context
from .base import KeypadMiniGame


class Logic(KeypadMiniGame):
    key = "logic"
    exam_target = 20
    answer_max_length = 2
    answer_placeholder = "?"

    PYRAMID_CENTER = (config.CENTER_X, 330)
    # Number positions relative to the pyramid's center.
    TOP_ROW_OFFSETS = ((-70, -59), (0, -59), (70, -59))
    ANSWER_OFFSET = (0, 63)

    def __init__(self, ctx: Context) -> None:
        super().__init__(ctx)
        self.pyramid = Sprite("logic/pyramid.png", center=self.PYRAMID_CENTER)
        self.chalk = Text(config.CHALK_FONT, 40, config.WHITE)
        self.top_row: list[int] = []
        self.new_question()

    def new_question(self) -> None:
        self.answer.clear()
        self.top_row = [random.randint(0, 9) for _ in range(3)]

    def expected_answer(self) -> str:
        a, b, c = self.top_row
        return str((a + b) + (b + c))

    def draw_game(self, surface: pygame.Surface) -> None:
        self.pyramid.draw(surface)
        if not self.started:
            return
        cx, cy = self.PYRAMID_CENTER
        for number, (dx, dy) in zip(self.top_row, self.TOP_ROW_OFFSETS, strict=True):
            self.chalk.draw(surface, number, (cx + dx, cy + dy), centered=True)
        dx, dy = self.ANSWER_OFFSET
        self.chalk.draw(surface, self.answer.display, (cx + dx, cy + dy), centered=True)
