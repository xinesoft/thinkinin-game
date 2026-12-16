"""Base classes for the timed mini-games."""

from __future__ import annotations

from dataclasses import dataclass
from typing import ClassVar

import pygame

from .. import config
from ..engine.graphics import Text
from ..engine.scene import Context, Scene
from ..engine.timer import Timer
from ..engine.ui import board_background, is_left_click
from .widgets import AnswerInput, Countdown, NumericKeypad


@dataclass(frozen=True)
class HudField:
    """A label with a value under it, centered on ``x``."""

    label_key: str
    x: int


HUD_LABEL_Y = 105
HUD_VALUE_Y = 155
SCORE_FIELD = HudField("hud.score", 150)
TIME_FIELD = HudField("hud.time", 360)
# Top-left corner "X" that leaves the round (phones have no Escape key).
QUIT_CENTER = (58, 58)
QUIT_HIT_SIZE = 64
# Where the game itself is drawn, below the HUD.
PLAY_TOP = 200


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
    board_size: ClassVar[tuple[int, int]] = config.FULL_BOARD_SIZE

    def __init__(self, ctx: Context) -> None:
        super().__init__(ctx)
        self.score = 0
        self.seconds_left = config.ROUND_SECONDS
        self.started = False
        self.completed = False
        self.countdown = Countdown(ctx)
        self.second_timer = Timer(1000)
        self.board = board_background(self.board_size)
        self.label_text = Text(config.CHALK_FONT, 30, config.WHITE)
        self.value_text = Text(config.UI_FONT, 40, config.RED)
        self.quit_text = Text(config.CHALK_FONT, 56, config.WHITE)
        self.quit_rect = pygame.Rect((0, 0), (QUIT_HIT_SIZE, QUIT_HIT_SIZE))
        self.quit_rect.center = QUIT_CENTER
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
        escape = event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE
        if escape or (is_left_click(event) and self.quit_rect.collidepoint(event.pos)):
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
        for field, value in ((SCORE_FIELD, self.score), (TIME_FIELD, self.seconds_left)):
            self.draw_hud_field(surface, field, value)
        self.quit_text.draw(surface, "x", QUIT_CENTER, centered=True)

    def draw_hud_field(self, surface: pygame.Surface, field: HudField, value: object) -> None:
        label = self.ctx.tr(field.label_key).strip()
        self.label_text.draw(surface, label, (field.x, HUD_LABEL_Y), centered=True)
        self.value_text.draw(surface, value, (field.x, HUD_VALUE_Y), centered=True)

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
    board_size = config.TOP_BOARD_SIZE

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
        self.board.draw(surface)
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
