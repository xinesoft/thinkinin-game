"""Simon: watch the color sequence, then repeat it."""

from __future__ import annotations

import random
from enum import Enum, auto

import pygame

from .. import config
from ..engine.graphics import Sprite
from ..engine.scene import Context
from ..engine.timer import Timer
from ..engine.ui import is_left_click
from .base import MiniGame


class Phase(Enum):
    WAITING = auto()  # short pause before the first sequence
    SHOWING = auto()  # the game plays the sequence
    INPUT = auto()  # the player repeats it
    JUDGED = auto()  # brief pause before the next sequence


class Simon(MiniGame):
    key = "simon"
    exam_target = 15

    SCALE = 1.4
    BOARD_CENTER = (config.CENTER_X, 520)
    # Each pad's top-left corner relative to the board's center, before scaling.
    PADS = (
        ("simon/red.png", (-133, -132)),
        ("simon/green.png", (2, -132)),
        ("simon/blue.png", (-133, 2)),
        ("simon/yellow.png", (2, 2)),
    )
    START_LENGTH = 3
    START_DELAY_MS = 1000
    STEP_MS = 700
    LIGHT_MS = 400
    JUDGED_MS = 400

    def __init__(self, ctx: Context) -> None:
        super().__init__(ctx)
        self.base = Sprite("simon/board.png", center=self.BOARD_CENTER, scale=self.SCALE)
        cx, cy = self.BOARD_CENTER
        self.pads = [
            Sprite(image, topleft=(cx + dx * self.SCALE, cy + dy * self.SCALE), scale=self.SCALE)
            for image, (dx, dy) in self.PADS
        ]
        self.sequence = [random.randrange(len(self.PADS)) for _ in range(self.START_LENGTH)]
        self.length = self.START_LENGTH
        self.inputs: list[int] = []
        self.step = 0
        self.phase = Phase.WAITING
        self.phase_timer = Timer(self.START_DELAY_MS)
        self.lit_pad: int | None = None
        self.light_timer = Timer(self.LIGHT_MS)

    def on_start(self) -> None:
        self.phase = Phase.WAITING
        self.phase_timer = Timer(self.START_DELAY_MS)

    def clock_running(self) -> bool:
        return self.phase in (Phase.INPUT, Phase.JUDGED)

    def light(self, pad: int) -> None:
        self.lit_pad = pad
        self.light_timer.restart()
        self.ctx.audio.play(f"simon/tone_{pad}.ogg")

    def start_showing(self) -> None:
        while len(self.sequence) < self.length:
            self.sequence.append(random.randrange(len(self.PADS)))
        self.phase = Phase.SHOWING
        self.step = 0
        self.phase_timer = Timer(self.STEP_MS)
        self.light(self.sequence[0])

    def on_event(self, event: pygame.event.Event) -> None:
        if (
            self.phase is not Phase.INPUT
            or not is_left_click(event)
            or not self.light_timer.expired
            or len(self.inputs) >= self.length
        ):
            return
        pad = next((i for i, p in enumerate(self.pads) if p.contains(event.pos)), None)
        if pad is not None:
            self.inputs.append(pad)
            self.light(pad)

    def on_update(self) -> None:
        if self.phase is Phase.WAITING and self.phase_timer.expired:
            self.start_showing()
        elif self.phase is Phase.SHOWING and self.phase_timer.cycle():
            self.step += 1
            if self.step == self.length:
                self.phase = Phase.INPUT
                self.inputs = []
            else:
                self.light(self.sequence[self.step])
        elif (
            self.phase is Phase.INPUT
            and len(self.inputs) == self.length
            and self.light_timer.expired
        ):
            if self.inputs == self.sequence[: self.length]:
                self.score += 1
                self.length += 1
            elif self.score > 0:
                self.score -= 1
                self.length -= 1
            self.phase = Phase.JUDGED
            self.phase_timer = Timer(self.JUDGED_MS)
        elif self.phase is Phase.JUDGED and self.phase_timer.expired:
            self.start_showing()

    def draw_game(self, surface: pygame.Surface) -> None:
        self.base.draw(surface)
        if self.lit_pad is not None and not self.light_timer.expired:
            self.pads[self.lit_pad].draw(surface)
