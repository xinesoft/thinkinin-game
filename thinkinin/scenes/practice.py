"""Practice mode: pick any mini-game and try to beat its high score."""

from __future__ import annotations

import functools

import pygame

from .. import config
from ..engine.graphics import Sprite, Text
from ..engine.scene import Context, Scene
from ..engine.ui import Button, Mascot, Typewriter, board_background, speech_bubble
from ..i18n import Language
from ..minigames import GAMES, MiniGame, play_round
from .results import ScoreScene

ICONS_PER_ROW = 5
ICON_ORIGIN = (config.SCREEN_WIDTH // 8, 275)
ICON_STEP = (40, 50)
TITLE_POSITION = (320, 190)
DESCRIPTION_POSITION = (326, 220)
BEST_SCORE_LABEL_POSITION = {Language.SPANISH: (368, 273), Language.ENGLISH: (420, 273)}
BEST_SCORE_POSITION = (506, 280)


class PracticeScene(Scene):
    def __init__(self, ctx: Context) -> None:
        super().__init__(ctx)
        self.board = board_background()
        self.bubble = speech_bubble()
        self.mascot = Mascot()
        self.logo = Sprite(ctx.localized("practice/{lang}/title.png"), center=(320, 100))
        self.tests_label = Sprite(
            ctx.localized("practice/{lang}/tests.png"), center=(config.SCREEN_WIDTH // 4, 200)
        )
        self.back_button = Button(
            ctx,
            ctx.localized("practice/{lang}/back.png"),
            ctx.localized("practice/{lang}/back_hover.png"),
            center=(100, config.SCREEN_HEIGHT - 80),
        )
        self.game_buttons: list[tuple[Button, type[MiniGame]]] = []
        for index, game in enumerate(GAMES):
            row, column = divmod(index, ICONS_PER_ROW)
            center = (ICON_ORIGIN[0] + column * ICON_STEP[0], ICON_ORIGIN[1] + row * ICON_STEP[1])
            button = Button(
                ctx,
                f"practice/icons/{index + 1}.png",
                f"practice/icons/{index + 1}_hover.png",
                center=center,
            )
            self.game_buttons.append((button, game))
        self.title_text = Text(config.UI_FONT, 20, config.ORANGE)
        self.small_text = Text(config.UI_FONT, 12, config.WHITE)
        self.score_text = Text(config.CHALK_FONT, 26, config.RED)
        self.description = Typewriter()
        self.hovered: Button | None = None
        self.hovered_game: type[MiniGame] | None = None

    def handle_event(self, event: pygame.event.Event) -> None:
        escape = event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE
        if escape or self.back_button.clicked(event):
            self.done = True
        else:
            for button, game in self.game_buttons:
                if button.clicked(event):
                    self.ctx.audio.play(config.SOUND_CLICK)
                    self.start(functools.partial(self.play, game))
                    break

    async def play(self, game: type[MiniGame]) -> None:
        result = await play_round(self.ctx, game)
        if result.completed:
            new_record = self.ctx.save.submit_score(game.key, result.score)
            await ScoreScene(self.ctx, result.score, new_record).run()

    def update(self) -> None:
        hovered: Button | None = None
        self.hovered_game = None
        for button, game in self.game_buttons:
            button.update()
            if button.hovered:
                hovered, self.hovered_game = button, game
        self.back_button.update()
        if self.back_button.hovered:
            hovered = self.back_button
        if hovered is not None and hovered is not self.hovered:
            key = (
                f"game.{self.hovered_game.key}.description"
                if self.hovered_game
                else "practice.back"
            )
            self.description.reset(self.ctx.tr(key))
        self.hovered = hovered

    def draw(self, surface: pygame.Surface) -> None:
        self.board.draw(surface)
        self.logo.draw(surface)
        self.bubble.draw(surface)
        self.tests_label.draw(surface)
        self.mascot.draw(surface, talking=self.hovered_game is not None)
        self.back_button.draw(surface)
        for button, _ in self.game_buttons:
            button.draw(surface)
        if self.hovered is not None:
            self.small_text.draw(surface, self.description.next_frame(), DESCRIPTION_POSITION)
        if self.hovered_game is not None:
            game = self.hovered_game
            self.title_text.draw(surface, self.ctx.tr(f"game.{game.key}.title"), TITLE_POSITION)
            self.small_text.draw(
                surface,
                self.ctx.tr("practice.best_score"),
                BEST_SCORE_LABEL_POSITION[self.ctx.language],
            )
            self.score_text.draw(
                surface, self.ctx.save.high_score(game.key), BEST_SCORE_POSITION, centered=True
            )
