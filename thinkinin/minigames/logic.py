"""Logic: complete the number pyramid where each cell is the sum of the two above."""

from __future__ import annotations

import random

import pygame

from .. import config
from ..engine.graphics import Sprite, Text
from ..engine.scene import Context
from .base import HudField, HudLayout, KeypadMiniGame


class Logic(KeypadMiniGame):
    key = "logic"
    exam_target = 20
    answer_max_length = 2
    answer_placeholder = "?"
    background = config.BOARD_TOP
    background_center = config.BOARD_TOP_CENTER
    hud_layout = HudLayout(
        score=HudField("hud.score", (70, 25), (140, 85)),
        time=HudField("hud.time", (480, 25), (525, 85)),
    )

    TOP_ROW_POSITIONS = ((250, 83), (320, 83), (390, 83))
    ANSWER_POSITION = (320, 205)

    def __init__(self, ctx: Context) -> None:
        super().__init__(ctx)
        self.pyramid = Sprite("practicas/hexa.png", center=config.BOARD_TOP_CENTER)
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
        for number, position in zip(self.top_row, self.TOP_ROW_POSITIONS, strict=True):
            self.chalk.draw(surface, number, position, centered=True)
        self.chalk.draw(surface, self.answer.display, self.ANSWER_POSITION, centered=True)
