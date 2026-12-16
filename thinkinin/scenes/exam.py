"""Exam mode: five random mini-games, each worth up to two points."""

from __future__ import annotations

import random

import pygame

from .. import config
from ..engine.graphics import Sprite, Text
from ..engine.scene import Context, Scene
from ..engine.ui import Button, Mascot, Typewriter, board_background
from ..minigames import GAMES, MiniGame, play_round
from .results import NameEntryScene, ScoreScene

MAIN_BUTTON_CENTER = (config.SCREEN_WIDTH // 2 - 80, config.SCREEN_HEIGHT - 100)
BACK_BUTTON_CENTER = (100, config.SCREEN_HEIGHT - 95)


class _ExamScreen(Scene):
    """Layout shared by the exam lobby and the screens between tests."""

    def __init__(self, ctx: Context, main_button: str) -> None:
        super().__init__(ctx)
        self.board = board_background()
        self.panel = Sprite("exam/panel.png", center=(320, 235))
        self.logo = Sprite(ctx.localized("exam/{lang}/title.png"), center=(320, 100))
        self.mascot = Mascot()
        self.main_button = Button(
            ctx,
            ctx.localized(f"exam/{{lang}}/{main_button}.png"),
            ctx.localized(f"exam/{{lang}}/{main_button}_hover.png"),
            center=MAIN_BUTTON_CENTER,
        )
        self.back_button = Button(
            ctx,
            ctx.localized("practice/{lang}/back.png"),
            ctx.localized("practice/{lang}/back_hover.png"),
            center=BACK_BUTTON_CENTER,
        )
        self.small_text = Text(config.UI_FONT, 12, config.WHITE)
        self.label_text = Text(config.UI_FONT, 15, config.WHITE)
        self.hint = Typewriter()

    def update(self) -> None:
        was_hovered = self.main_button.hovered
        self.main_button.update()
        self.back_button.update()
        if self.main_button.hovered and not was_hovered:
            self.hint.reset()

    def draw(self, surface: pygame.Surface) -> None:
        self.board.draw(surface)
        self.panel.draw(surface)
        self.logo.draw(surface)
        self.mascot.draw(surface, talking=self.main_button.hovered)
        self.main_button.draw(surface)
        self.back_button.draw(surface)


class ExamScene(_ExamScreen):
    """The exam lobby, showing the best student so far."""

    def __init__(self, ctx: Context) -> None:
        super().__init__(ctx, "start")
        self.hint.reset(ctx.tr("exam.intro"))
        self.record_text = Text(config.CHALK_FONT, 30, config.RED)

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
        if self.main_button.hovered:
            self.small_text.draw(surface, self.hint.next_frame(), (185, 180))
        self.label_text.draw(surface, self.ctx.tr("exam.best_header"), (185, 220))
        record = self.ctx.save.exam_record
        self.record_text.draw(surface, record.name, (235, 265), centered=True)
        self.record_text.draw(surface, f"{record.score:.1f}", (425, 265), centered=True)


class BetweenTestsScene(_ExamScreen):
    """Announces the next test. The player continues or abandons the exam."""

    def __init__(self, ctx: Context, number: int, game: type[MiniGame]) -> None:
        super().__init__(ctx, "continue")
        self.number = number
        self.game = game
        self.hint.reset(ctx.tr(f"game.{game.key}.description"))
        self.title_text = Text(config.UI_FONT, 20, config.ORANGE)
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
        self.label_text.draw(
            surface, self.ctx.tr("exam.test_number", number=self.number), (185, 175)
        )
        self.title_text.draw(surface, self.ctx.tr(f"game.{self.game.key}.title"), (200, 200))
        if self.main_button.hovered:
            self.small_text.draw(surface, self.hint.next_frame(), (220, 240))
