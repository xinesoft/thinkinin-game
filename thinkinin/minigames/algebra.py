"""Algebra: type the result of an arithmetic expression."""

from __future__ import annotations

import operator
import random
from collections.abc import Callable

import pygame

from .. import config
from ..engine.graphics import Text
from ..engine.scene import Context
from .base import KeypadMiniGame, board_hud

OPERATIONS: dict[str, Callable[[int, int], int]] = {
    "+": operator.add,
    "-": operator.sub,
    "x": operator.mul,
    ":": operator.floordiv,
}


def evaluate(a: int, op1: str, b: int, op2: str, c: int) -> int:
    """Evaluate ``a op1 b op2 c`` with multiplication taking precedence."""
    if op2 == "x" and op1 != "x":
        return OPERATIONS[op1](a, b * c)
    return OPERATIONS[op2](OPERATIONS[op1](a, b), c)


def one_operation() -> tuple[list[object], int]:
    a, b = random.randint(0, 10), random.randint(0, 10)
    op = random.choice("+-x:")
    if op == ":":
        b = b or random.randint(1, 10)
        while a % b:
            a, b = random.randint(1, 10), random.randint(1, 10)
    return [a, op, b], OPERATIONS[op](a, b)


def two_operations() -> tuple[list[object], int]:
    a, b, c = (random.randint(0, 10) for _ in range(3))
    op1, op2 = random.choice("+-x"), random.choice("+-x")
    return [a, op1, b, op2, c], evaluate(a, op1, b, op2, c)


class Algebra(KeypadMiniGame):
    key = "algebra"
    exam_target = 25
    hud_layout = board_hud(25, 85)
    background = config.BOARD_TOP
    background_center = config.BOARD_TOP_CENTER
    keypad_above_board = False

    TWO_OPERATIONS_FROM_SCORE = 5
    EXPRESSION_Y = 175
    # Horizontal offsets from the screen center for each token, then "=" and the answer.
    ONE_OPERATION_X = (-100, -50, 0, 50, 105)
    TWO_OPERATIONS_X = (-165, -115, -65, -15, 35, 75, 140)

    def __init__(self, ctx: Context) -> None:
        super().__init__(ctx)
        self.chalk = Text(config.CHALK_FONT, 50, config.WHITE)
        self.terms: list[object] = []
        self.result = 0
        self.new_question()

    def new_question(self) -> None:
        self.answer.clear()
        generate = one_operation if self.score < self.TWO_OPERATIONS_FROM_SCORE else two_operations
        self.terms, self.result = generate()
        while self.result < 0:
            self.terms, self.result = generate()

    def expected_answer(self) -> str:
        return str(self.result)

    def draw_game(self, surface: pygame.Surface) -> None:
        if not self.started:
            return
        offsets = self.ONE_OPERATION_X if len(self.terms) == 3 else self.TWO_OPERATIONS_X
        tokens = [*self.terms, "=", self.answer.display]
        for token, dx in zip(tokens, offsets, strict=True):
            self.chalk.draw(
                surface, token, (config.SCREEN_WIDTH // 2 + dx, self.EXPRESSION_Y), centered=True
            )
