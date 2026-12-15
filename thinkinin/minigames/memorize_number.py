"""Memorize Number: a number flashes briefly; type it back."""

from __future__ import annotations

import random

import pygame

from .. import config
from ..engine.graphics import Text
from ..engine.scene import Context
from ..engine.timer import Timer
from .base import KeypadMiniGame, board_hud


class MemorizeNumber(KeypadMiniGame):
    key = "memorize_number"
    exam_target = 20
    hud_layout = board_hud(25, 85)
    background = config.BOARD_TOP
    background_center = config.BOARD_TOP_CENTER
    keypad_above_board = False

    REVEAL_MS = 1000
    NUMBER_POSITION = (config.SCREEN_WIDTH // 2, 180)

    def __init__(self, ctx: Context) -> None:
        super().__init__(ctx)
        self.chalk = Text(config.CHALK_FONT, 100, config.WHITE)
        self.reveal_timer = Timer(self.REVEAL_MS)
        self.number = ""

    def digit_count(self) -> int:
        if self.score >= 10:
            return 6
        if self.score >= 6:
            return 5
        if self.score >= 3:
            return 4
        return 3

    def on_start(self) -> None:
        super().on_start()
        self.new_question()

    def new_question(self) -> None:
        digits = self.digit_count()
        self.number = "".join(random.choice("0123456789") for _ in range(digits))
        self.answer.max_length = digits
        self.answer.clear()
        self.reveal_timer.restart()

    def accepts_input(self) -> bool:
        return self.reveal_timer.expired

    def expected_answer(self) -> str:
        return self.number

    def draw_game(self, surface: pygame.Surface) -> None:
        if not self.started:
            return
        shown = self.number if not self.reveal_timer.expired else self.answer.display
        self.chalk.draw(surface, shown, self.NUMBER_POSITION, centered=True)
