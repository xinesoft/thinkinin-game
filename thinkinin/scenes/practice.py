"""Practice mode: pick any mini-game and try to beat its high score.

The games are listed one per row, each with its description and best score,
so everything can be read and tapped without hovering.
"""

from __future__ import annotations

import functools

import pygame

from .. import config
from ..engine.graphics import Sprite, Text
from ..engine.scene import Context, Scene
from ..engine.ui import Button, board_background, is_left_click
from ..minigames import GAMES, MiniGame, play_round
from .results import ScoreScene

LIST_TOP = 218
ROW_HEIGHT = 63
ROW_RECT = pygame.Rect(40, 0, config.SCREEN_WIDTH - 80, ROW_HEIGHT - 7)
TEXT_LEFT = 98
SCORE_X = 404


def _row_background(highlighted: bool) -> pygame.Surface:
    surface = pygame.Surface(ROW_RECT.size, pygame.SRCALPHA)
    fill = (255, 255, 255, 46 if highlighted else 16)
    pygame.draw.rect(surface, fill, surface.get_rect(), border_radius=12)
    pygame.draw.rect(surface, (255, 255, 255, 80), surface.get_rect(), width=2, border_radius=12)
    return surface


class GameRow:
    """One mini-game in the list: number, title, description and best score."""

    def __init__(self, ctx: Context, index: int, game: type[MiniGame]) -> None:
        self.ctx = ctx
        self.game = game
        self.rect = ROW_RECT.move(0, LIST_TOP + index * ROW_HEIGHT)
        self.number = Sprite(
            f"practice/icons/{index + 1}.png", center=(68, self.rect.centery), scale=1.15
        )
        self.hovered = False

    def update(self) -> None:
        was_hovered = self.hovered
        self.hovered = not self.ctx.using_touch and self.rect.collidepoint(pygame.mouse.get_pos())
        if self.hovered and not was_hovered:
            self.ctx.audio.play(config.SOUND_HOVER)


class PracticeScene(Scene):
    def __init__(self, ctx: Context) -> None:
        super().__init__(ctx)
        self.board = board_background()
        self.logo = Sprite(
            ctx.localized("practice/{lang}/title.png"),
            center=(config.CENTER_X, config.TITLE_Y - 10),
            scale=0.9,
        )
        self.back_button = Button(
            ctx,
            ctx.localized("practice/{lang}/back.png"),
            ctx.localized("practice/{lang}/back_hover.png"),
            center=(config.CENTER_X, config.BACK_BUTTON_Y),
            scale=1.6,
        )
        self.rows = [GameRow(ctx, index, game) for index, game in enumerate(GAMES)]
        self.row_backgrounds = {flag: _row_background(flag) for flag in (False, True)}
        self.title_text = Text(config.UI_FONT, 19, config.ORANGE)
        self.description_text = Text(config.UI_FONT, 13, config.WHITE)
        self.label_text = Text(config.UI_FONT, 11, config.WHITE)
        self.score_text = Text(config.CHALK_FONT, 32, config.RED)

    def handle_event(self, event: pygame.event.Event) -> None:
        escape = event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE
        if escape or self.back_button.clicked(event):
            self.done = True
        elif is_left_click(event):
            row = next((r for r in self.rows if r.rect.collidepoint(event.pos)), None)
            if row:
                self.ctx.audio.play(config.SOUND_CLICK)
                self.start(functools.partial(self.play, row.game))

    async def play(self, game: type[MiniGame]) -> None:
        result = await play_round(self.ctx, game)
        if result.completed:
            new_record = self.ctx.save.submit_score(game.key, result.score)
            await ScoreScene(self.ctx, result.score, new_record).run()

    def update(self) -> None:
        for row in self.rows:
            row.update()
        self.back_button.update()

    def draw(self, surface: pygame.Surface) -> None:
        self.board.draw(surface)
        self.logo.draw(surface)
        best_label = self.ctx.tr("practice.best_short")
        for row in self.rows:
            rect, key = row.rect, row.game.key
            surface.blit(self.row_backgrounds[row.hovered], rect)
            row.number.draw(surface)
            self.title_text.draw(surface, self.ctx.tr(f"game.{key}.title"), (TEXT_LEFT, rect.y + 5))
            self.description_text.draw(
                surface, self.ctx.tr(f"game.{key}.description"), (TEXT_LEFT, rect.y + 31)
            )
            self.label_text.draw(surface, best_label, (SCORE_X, rect.y + 11), centered=True)
            self.score_text.draw(
                surface, self.ctx.save.high_score(key), (SCORE_X, rect.y + 35), centered=True
            )
        self.back_button.draw(surface)
