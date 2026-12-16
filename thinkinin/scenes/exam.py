"""Exam mode: five random mini-games, each worth up to two points."""

from __future__ import annotations

import random

import pygame

from .. import config
from ..engine.graphics import Sprite, Text
from ..engine.scene import Context, Scene
from ..engine.ui import Button, Mascot, SpeechBubble, Typewriter, board_background
from ..minigames import GAMES, MiniGame, play_round
from .results import NameEntryScene, ScoreScene

PANEL_CENTER = (config.CENTER_X, 330)
MAIN_BUTTON_CENTER = (config.CENTER_X, 500)
# The snail and its bubble sit a little higher than in the menu, above the back button.
BUBBLE_TOPLEFT = (40, 580)
MASCOT_POSITION = (205, 700)


class _ExamScreen(Scene):
    """Layout shared by the exam lobby and the screens between tests.

    Title at the top, an information panel, the main button, then the snail
    explaining what happens next.
    """

    def __init__(self, ctx: Context, main_button: str) -> None:
        super().__init__(ctx)
        self.board = board_background()
        self.panel = Sprite("exam/panel.png", center=PANEL_CENTER, scale=1.15)
        self.logo = Sprite(
            ctx.localized("exam/{lang}/title.png"), center=(config.CENTER_X, config.TITLE_Y)
        )
        self.bubble = SpeechBubble(BUBBLE_TOPLEFT)
        self.mascot = Mascot(MASCOT_POSITION)
        self.main_button = Button(
            ctx,
            ctx.localized(f"exam/{{lang}}/{main_button}.png"),
            ctx.localized(f"exam/{{lang}}/{main_button}_hover.png"),
            center=MAIN_BUTTON_CENTER,
            scale=1.8,
        )
        self.back_button = Button(
            ctx,
            ctx.localized("practice/{lang}/back.png"),
            ctx.localized("practice/{lang}/back_hover.png"),
            center=(config.CENTER_X, config.BACK_BUTTON_Y),
            scale=1.6,
        )
        self.label_text = Text(config.UI_FONT, 16, config.WHITE)
        self.hint = Typewriter()

    def update(self) -> None:
        self.main_button.update()
        self.back_button.update()

    def draw(self, surface: pygame.Surface) -> None:
        self.board.draw(surface)
        self.logo.draw(surface)
        self.panel.draw(surface)
        self.main_button.draw(surface)
        self.back_button.draw(surface)
        message = self.hint.next_frame()
        self.bubble.draw(surface, message)
        self.mascot.draw(surface, talking=len(message) < len(self.hint.text))


class ExamScene(_ExamScreen):
    """The exam lobby, showing the best student so far."""

    def __init__(self, ctx: Context) -> None:
        super().__init__(ctx, "start")
        self.hint.reset(ctx.tr("exam.intro"))
        self.record_text = Text(config.CHALK_FONT, 46, config.RED)

    def handle_event(self, event: pygame.event.Event) -> None:
        if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
            self.done = True
        elif self.main_button.clicked(event):
            self.ctx.audio.play(config.SOUND_CLICK)
            self.start(self.take_exam)
        elif self.back_button.clicked(event):
            self.done = True

    async def take_exam(self) -> None:
        tests = random.sample(GAMES, config.EXAM_TEST_COUNT)
        total = 0.0
        for number, game in enumerate(tests, start=1):
            if not await BetweenTestsScene(self.ctx, number, game).proceed():
                return
            result = await play_round(self.ctx, game)
            if not result.completed:
                return
            total += game.exam_points(result.score)
        total = round(total, 1)
        new_record = self.ctx.save.is_exam_record(total)
        await ScoreScene(self.ctx, total, new_record, step=0.1, decimals=1).run()
        if new_record:
            name = await NameEntryScene(self.ctx).ask()
            self.ctx.save.set_exam_record(total, name)

    def draw(self, surface: pygame.Surface) -> None:
        super().draw(surface)
        record = self.ctx.save.exam_record
        cy = PANEL_CENTER[1]
        for x, label, value in (
            (150, "exam.best_student", record.name),
            (340, "exam.score", f"{record.score:.1f}"),
        ):
            self.label_text.draw(surface, self.ctx.tr(label), (x, cy - 45), centered=True)
            self.record_text.draw(surface, value, (x, cy + 15), centered=True)


class BetweenTestsScene(_ExamScreen):
    """Announces the next test. The player continues or abandons the exam."""

    def __init__(self, ctx: Context, number: int, game: type[MiniGame]) -> None:
        super().__init__(ctx, "continue")
        self.number = number
        self.game = game
        self.hint.reset(ctx.tr(f"game.{game.key}.description"))
        self.title_text = Text(config.UI_FONT, 26, config.ORANGE)
        self.accepted = False

    async def proceed(self) -> bool:
        """Run the screen; True if the player chose to take the test."""
        await self.run()
        return self.accepted

    def handle_event(self, event: pygame.event.Event) -> None:
        if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
            self.done = True
        elif self.main_button.clicked(event):
            self.ctx.audio.play(config.SOUND_CLICK)
            self.accepted = True
            self.done = True
        elif self.back_button.clicked(event):
            self.ctx.audio.play(config.SOUND_CLICK)
            self.done = True

    def draw(self, surface: pygame.Surface) -> None:
        super().draw(surface)
        cy = PANEL_CENTER[1]
        heading = self.ctx.tr("exam.test_of", number=self.number, total=config.EXAM_TEST_COUNT)
        self.label_text.draw(surface, heading, (config.CENTER_X, cy - 35), centered=True)
        title = self.ctx.tr(f"game.{self.game.key}.title")
        self.title_text.draw(surface, title, (config.CENTER_X, cy + 15), centered=True)
