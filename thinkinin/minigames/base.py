"""Base classes for the timed mini-games."""

from __future__ import annotations

from dataclasses import dataclass
from typing import ClassVar

import pygame

from .. import config
from ..engine.graphics import Point, Sprite, Text
from ..engine.scene import Context, Scene
from ..engine.timer import Timer
from .widgets import AnswerInput, Countdown, NumericKeypad


@dataclass(frozen=True)
class HudField:
    label_key: str
    label_pos: Point
    value_pos: Point


@dataclass(frozen=True)
class HudLayout:
    score: HudField
    time: HudField


def board_hud(label_y: int, value_y: int) -> HudLayout:
    """The most common HUD: score on the left, time on the right."""
    return HudLayout(
        score=HudField("hud.score", (140, label_y), (210, value_y)),
        time=HudField("hud.time", (410, label_y), (455, value_y)),
    )


@dataclass(frozen=True)
class RoundResult:
    score: int
    completed: bool
    """False when the player left the round early with Escape."""


class MiniGame(Scene):
    """A 60-second round: a 3-2-1 countdown, then play until time runs out.

    Subclasses set the class attributes and override the ``on_*`` hooks and
    :meth:`draw_game`. Each correct answer usually adds a point and each
    mistake removes one (never below zero), see :meth:`reward`.
    """

    key: ClassVar[str]
    """Identifier used for translations and saved high scores."""
    exam_target: ClassVar[int]
    """Score that earns the full exam points for this test."""
    hud_layout: ClassVar[HudLayout] = board_hud(35, 95)
    background: ClassVar[str] = config.BOARD_FULL
    background_center: ClassVar[Point] = config.SCREEN_CENTER

    def __init__(self, ctx: Context) -> None:
        super().__init__(ctx)
        self.score = 0
        self.seconds_left = config.ROUND_SECONDS
        self.started = False
        self.completed = False
        self.countdown = Countdown(ctx)
        self.second_timer = Timer(1000)
        self.board = Sprite(self.background, center=self.background_center)
        self.label_text = Text(config.CHALK_FONT, 30, config.WHITE)
        self.value_text = Text(config.UI_FONT, 40, config.RED)
        ctx.audio.load_random_game_music()

    @classmethod
    def exam_points(cls, score: int) -> float:
        return min(score, cls.exam_target) / cls.exam_target * config.EXAM_POINTS_PER_TEST

    async def play(self) -> RoundResult:
        """Run the round and report how it went."""
        await self.run()
        return RoundResult(self.score, self.completed)

    @property
    def cursor_visible(self) -> bool:
        return self.started

    def reward(self, correct: bool) -> None:
        if correct:
            self.score += 1
        elif self.score > 0:
            self.score -= 1

    # --- Scene hooks ------------------------------------------------------

    def handle_event(self, event: pygame.event.Event) -> None:
        if not self.started:
            return
        if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
            self.done = True
        else:
            self.on_event(event)

    def update(self) -> None:
        if not self.started:
            if self.countdown.update():
                self.started = True
                self.second_timer.restart()
                self.ctx.audio.play_music()
                self.on_start()
            return
        self.on_update()
        if self.clock_running() and self.second_timer.cycle():
            self.seconds_left -= 1
            if self.seconds_left < 0:
                self.seconds_left = 0
                self.completed = True
                self.done = True

    def draw(self, surface: pygame.Surface) -> None:
        self.board.draw(surface)
        self.draw_game(surface)
        self.draw_hud(surface)
        self.countdown.draw(surface)

    def draw_hud(self, surface: pygame.Surface) -> None:
        layout = self.hud_layout
        for field, value in ((layout.score, self.score), (layout.time, self.seconds_left)):
            self.draw_hud_field(surface, field, value)

    def draw_hud_field(self, surface: pygame.Surface, field: HudField, value: object) -> None:
        self.label_text.draw(surface, self.ctx.tr(field.label_key), field.label_pos)
        self.value_text.draw(surface, value, field.value_pos, centered=True)

    # --- Mini-game hooks --------------------------------------------------

    def on_start(self) -> None:
        """Called once when the countdown ends."""

    def on_event(self, event: pygame.event.Event) -> None:
        """Handle input while the round is running."""

    def on_update(self) -> None:
        """Per-frame logic while the round is running."""

    def clock_running(self) -> bool:
        """Whether the round clock is ticking (some games pause it)."""
        return True

    def draw_game(self, surface: pygame.Surface) -> None:
        """Draw the game elements on top of the board."""


class KeypadMiniGame(MiniGame):
    """A mini-game answered by typing a number on the keypad."""

    answer_max_length: ClassVar[int] = 4
    answer_placeholder: ClassVar[str] = "_"
    keypad_above_board: ClassVar[bool] = True

    def __init__(self, ctx: Context) -> None:
        super().__init__(ctx)
        self.keypad = NumericKeypad(ctx)
        self.answer = AnswerInput(self.answer_max_length, self.answer_placeholder)

    def on_start(self) -> None:
        self.keypad.active = True

    def on_event(self, event: pygame.event.Event) -> None:
        key = self.keypad.key_for_event(event)
        if key is None or not self.accepts_input():
            return
        self.ctx.audio.play(config.SOUND_CLICK)
        if self.answer.press(key):
            self.reward(self.answer.value == self.expected_answer())
            self.new_question()

    def on_update(self) -> None:
        self.keypad.update()

    def draw(self, surface: pygame.Surface) -> None:
        if not self.keypad_above_board:
            self.keypad.draw(surface)
        self.board.draw(surface)
        if self.keypad_above_board:
            self.keypad.draw(surface)
        self.draw_game(surface)
        self.draw_hud(surface)
        self.countdown.draw(surface)

    def accepts_input(self) -> bool:
        return True

    def expected_answer(self) -> str:
        raise NotImplementedError

    def new_question(self) -> None:
        raise NotImplementedError
