"""End-of-round score screens and high-score name entry."""

from __future__ import annotations

import pygame

from .. import config
from ..engine.graphics import Sprite, Text
from ..engine.scene import Context, Scene
from ..engine.timer import Timer
from ..engine.ui import Button, board_background

CENTER_X = config.SCREEN_WIDTH // 2
SCORE_POSITION = (CENTER_X, config.SCREEN_HEIGHT // 2 + 20)


class _ResultsBase(Scene):
    def __init__(self, ctx: Context) -> None:
        super().__init__(ctx)
        self.board = board_background()
        self.logo = Sprite(ctx.localized("results/{lang}/title.png"), center=(CENTER_X, 100))
        self.continue_button = Button(
            ctx,
            ctx.localized("results/{lang}/continue.png"),
            ctx.localized("results/{lang}/continue_hover.png"),
            center=(CENTER_X, 370),
        )


class ScoreScene(_ResultsBase):
    """Counts the score up on the board, then offers to continue.

    Shows a "record" badge when the score is a new best.
    """

    REVEAL_DELAY_MS = 1000

    def __init__(
        self, ctx: Context, score: float, new_record: bool, step: float = 1, decimals: int = 0
    ) -> None:
        super().__init__(ctx)
        self.score = score
        self.new_record = new_record
        self.step = step
        self.decimals = decimals
        self.shown = 0.0
        self.reveal_timer: Timer | None = None
        self.record_badge = Sprite(
            ctx.localized("results/{lang}/new_record.png"), center=SCORE_POSITION
        )
        self.number = Text(config.CHALK_FONT, 200, config.CHALK_YELLOW)

    @property
    def revealed(self) -> bool:
        return self.reveal_timer is not None and self.reveal_timer.expired

    def handle_event(self, event: pygame.event.Event) -> None:
        if self.revealed and self.continue_button.clicked(event):
            self.ctx.audio.play(config.SOUND_CLICK)
            self.done = True

    def update(self) -> None:
        if self.shown < self.score:
            self.shown = min(self.score, self.shown + self.step)
        elif self.reveal_timer is None:
            self.reveal_timer = Timer(self.REVEAL_DELAY_MS)
        self.continue_button.update(enabled=self.revealed)

    def draw(self, surface: pygame.Surface) -> None:
        self.board.draw(surface)
        self.logo.draw(surface)
        self.number.draw(surface, f"{self.shown:.{self.decimals}f}", SCORE_POSITION, centered=True)
        if self.revealed:
            if self.new_record:
                self.record_badge.draw(surface)
            self.continue_button.draw(surface)


class NameEntryScene(_ResultsBase):
    """Asks the player for a 3-7 letter name for the exam hall of fame."""

    MIN_LENGTH = 3
    MAX_LENGTH = 7

    def __init__(self, ctx: Context) -> None:
        super().__init__(ctx)
        self.prompt = Sprite(
            ctx.localized("results/{lang}/name_prompt.png"), center=(CENTER_X, 200)
        )
        self.text = Text(config.CHALK_FONT, 75, config.CHALK_YELLOW)
        self.name = ""

    @property
    def valid(self) -> bool:
        return len(self.name) >= self.MIN_LENGTH

    def handle_event(self, event: pygame.event.Event) -> None:
        if event.type == pygame.KEYDOWN:
            if pygame.K_a <= event.key <= pygame.K_z and len(self.name) < self.MAX_LENGTH:
                self.name += chr(event.key)
            elif event.key == pygame.K_BACKSPACE:
                self.name = self.name[:-1]
            elif event.key in (pygame.K_RETURN, pygame.K_KP_ENTER) and self.valid:
                self.done = True
        elif self.valid and self.continue_button.clicked(event):
            self.ctx.audio.play(config.SOUND_CLICK)
            self.done = True

    def update(self) -> None:
        self.continue_button.update(enabled=self.valid)

    def draw(self, surface: pygame.Surface) -> None:
        self.board.draw(surface)
        self.logo.draw(surface)
        self.prompt.draw(surface)
        self.text.draw(
            surface, self.name or "_", (CENTER_X, config.SCREEN_HEIGHT // 2 + 40), centered=True
        )
        self.continue_button.draw(surface)

    async def ask(self) -> str:
        await self.run()
        return self.name
