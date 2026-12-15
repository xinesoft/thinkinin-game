"""Signs: pick the operator that makes the equation true."""

from __future__ import annotations

import random

import pygame

from .. import config
from ..engine.graphics import Text
from ..engine.scene import Context
from ..engine.timer import Timer
from ..engine.ui import is_left_click
from .algebra import OPERATIONS
from .base import MiniGame, board_hud
from .widgets import SignPad

# Same order as the sign pad buttons.
OPERATORS = ("+", "-", "x", ":")
DISPLAYED_SIGNS = ("+", "-", "*", "/")


class Signs(MiniGame):
    key = "signs"
    exam_target = 25
    hud_layout = board_hud(40, 100)

    JUDGE_DELAY_MS = 300
    EXPRESSION_Y = 210
    TOKEN_X = (-100, -50, 0, 50, 105)

    def __init__(self, ctx: Context) -> None:
        super().__init__(ctx)
        self.pad = SignPad()
        self.chalk = Text(config.CHALK_FONT, 50, config.WHITE)
        self.chosen: int | None = None
        self.judge_timer: Timer | None = None
        self.new_question()

    def new_question(self) -> None:
        self.a, self.b = random.randint(3, 10), random.randint(2, 10)
        self.operator = random.randrange(len(OPERATORS))
        if OPERATORS[self.operator] == ":":
            while self.a % self.b:
                self.a, self.b = random.randint(1, 10), random.randint(1, 10)
        self.result = OPERATIONS[OPERATORS[self.operator]](self.a, self.b)
        self.chosen = None

    def on_start(self) -> None:
        self.pad.active = True

    def on_event(self, event: pygame.event.Event) -> None:
        if not is_left_click(event):
            return
        sign = self.pad.sign_at(event.pos)
        if sign is not None:
            self.chosen = sign
            self.judge_timer = Timer(self.JUDGE_DELAY_MS)

    def on_update(self) -> None:
        if self.judge_timer and self.judge_timer.expired:
            self.judge_timer = None
            self.reward(self.chosen == self.operator)
            self.new_question()

    def draw_game(self, surface: pygame.Surface) -> None:
        self.pad.draw(surface)
        if not self.started:
            return
        sign = "_" if self.chosen is None else DISPLAYED_SIGNS[self.chosen]
        tokens = (self.a, sign, self.b, "=", self.result)
        for token, dx in zip(tokens, self.TOKEN_X, strict=True):
            self.chalk.draw(
                surface, token, (config.SCREEN_WIDTH // 2 + dx, self.EXPRESSION_Y), centered=True
            )
