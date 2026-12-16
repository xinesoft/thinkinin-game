"""Options: fullscreen, volume, language and resetting saved scores.

Changes are only applied (and saved) when the player presses "Apply".
"""

from __future__ import annotations

import pygame

from .. import config
from ..engine.graphics import Sprite, Text
from ..engine.scene import Context, Scene
from ..engine.ui import Button, board_background
from ..i18n import Language

LABEL_X = 170
VALUE_X = 385
FIRST_ROW_Y = 270
ROW_SPACING = 95
ROW_HEIGHT = 80
VOLUME_STEP = 10


def _row_rect(index: int) -> pygame.Rect:
    """A whole row (label and value) is one tap target."""
    rect = pygame.Rect(36, 0, config.SCREEN_WIDTH - 72, ROW_HEIGHT)
    rect.centery = FIRST_ROW_Y + index * ROW_SPACING
    return rect


def _row_y(index: int) -> int:
    return FIRST_ROW_Y + index * ROW_SPACING


class OptionsScene(Scene):
    def __init__(self, ctx: Context) -> None:
        super().__init__(ctx)
        self.board = board_background()
        self.value_text = Text(config.CHALK_FONT, 50, config.VOLUME_ORANGE)
        settings = ctx.save.settings
        self.fullscreen = settings.fullscreen
        self.language = settings.language
        self.volume = settings.volume
        self.reset_scores = False
        self.load_localized()

    def load_localized(self) -> None:
        ctx = self.ctx

        def button(name: str, center: tuple[float, float], scale: float = 1.0) -> Button:
            return Button(
                ctx,
                ctx.localized(f"options/{{lang}}/{name}.png"),
                ctx.localized(f"options/{{lang}}/{name}_hover.png"),
                center=center,
                scale=scale,
            )

        self.logo = Sprite(
            ctx.localized("options/{lang}/title.png"), center=(config.CENTER_X, config.TITLE_Y)
        )
        self.fullscreen_button = button("fullscreen", (LABEL_X, _row_y(0)))
        self.volume_button = button("volume", (LABEL_X, _row_y(1)), 1.25)
        self.language_button = button("language", (LABEL_X, _row_y(2)), 1.25)
        self.reset_button = button("reset_scores", (LABEL_X, _row_y(3)), 1.1)
        self.apply_button = button("apply", (config.CENTER_X, 690), 1.3)
        self.back_button = button("back", (config.CENTER_X, config.BACK_BUTTON_Y), 1.5)
        self.rows = {
            self.fullscreen_button: _row_rect(0),
            self.volume_button: _row_rect(1),
            self.language_button: _row_rect(2),
            self.reset_button: _row_rect(3),
        }
        self.buttons = [
            self.fullscreen_button,
            self.volume_button,
            self.language_button,
            self.reset_button,
            self.apply_button,
            self.back_button,
        ]
        yes_no_rows = (_row_y(0), _row_y(3))
        self.yes = {
            y: Sprite(ctx.localized("options/{lang}/yes.png"), center=(VALUE_X, y), scale=1.3)
            for y in yes_no_rows
        }
        self.no = {
            y: Sprite(ctx.localized("options/{lang}/no.png"), center=(VALUE_X, y), scale=1.3)
            for y in yes_no_rows
        }
        self.flags = {
            language: Sprite(
                f"options/flag_{language.code}.png", center=(VALUE_X, _row_y(2)), scale=0.85
            )
            for language in Language
        }
        self.row_highlight = pygame.Surface(_row_rect(0).size, pygame.SRCALPHA)
        pygame.draw.rect(
            self.row_highlight, (255, 255, 255, 34), self.row_highlight.get_rect(), border_radius=14
        )

    def _row_pressed(self, button: Button, event: pygame.event.Event) -> bool:
        return self.rows[button].collidepoint(event.pos)

    def handle_event(self, event: pygame.event.Event) -> None:
        if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
            self.done = True
            return
        if event.type != pygame.MOUSEBUTTONDOWN:
            return
        if self._row_pressed(self.fullscreen_button, event):
            self.fullscreen = not self.fullscreen
        elif self._row_pressed(self.language_button, event):
            self.language = self.language.toggled()
        elif self._row_pressed(self.reset_button, event):
            self.reset_scores = not self.reset_scores
        elif self._row_pressed(self.volume_button, event):
            if event.button == 1:
                # Wraps from 100 back to 0, so it can be lowered without a right click.
                self.volume = self.volume + VOLUME_STEP if self.volume < 100 else 0
            elif event.button == 3:
                self.volume = max(0, self.volume - VOLUME_STEP)
        elif self.apply_button.pressed(event):
            self.ctx.audio.play(config.SOUND_CLICK)
            self.apply()
            return
        elif self.back_button.pressed(event):
            self.done = True
        else:
            return
        self.ctx.audio.play(config.SOUND_CLICK)

    def apply(self) -> None:
        ctx = self.ctx
        settings = ctx.save.settings
        if self.reset_scores:
            ctx.save.reset_scores()
            self.reset_scores = False
        settings.fullscreen = self.fullscreen
        settings.volume = self.volume
        ctx.display.set_fullscreen(self.fullscreen)
        ctx.audio.volume = self.volume
        if settings.language != self.language:
            settings.language = self.language
            self.load_localized()
        ctx.save.save()
        ctx.audio.play_menu_theme()

    def update(self) -> None:
        mouse = pygame.mouse.get_pos()
        for button in self.buttons:
            button.update()
            # Hovering anywhere on a row highlights its label.
            if (
                button in self.rows
                and not self.ctx.using_touch
                and self.rows[button].collidepoint(mouse)
            ):
                button.hovered = True

    def draw(self, surface: pygame.Surface) -> None:
        self.board.draw(surface)
        self.logo.draw(surface)
        for button, rect in self.rows.items():
            if button.hovered:
                surface.blit(self.row_highlight, rect)
        for button in self.buttons:
            button.draw(surface)
        self.value_text.draw(surface, self.volume, (VALUE_X, _row_y(1)), centered=True)
        (self.yes if self.fullscreen else self.no)[_row_y(0)].draw(surface)
        self.flags[self.language].draw(surface)
        (self.yes if self.reset_scores else self.no)[_row_y(3)].draw(surface)
