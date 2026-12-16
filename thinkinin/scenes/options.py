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

LABEL_X = config.SCREEN_WIDTH / 5 * 2
VALUE_X = config.SCREEN_WIDTH / 5 * 3.5
VOLUME_STEP = 10


class OptionsScene(Scene):
    def __init__(self, ctx: Context) -> None:
        super().__init__(ctx)
        self.board = board_background()
        self.value_text = Text(config.CHALK_FONT, 40, config.VOLUME_ORANGE)
        settings = ctx.save.settings
        self.fullscreen = settings.fullscreen
        self.language = settings.language
        self.volume = settings.volume
        self.reset_scores = False
        self.load_localized()

    def load_localized(self) -> None:
        ctx = self.ctx

        def button(name: str, center: tuple[float, float]) -> Button:
            return Button(
                ctx,
                ctx.localized(f"options/{{lang}}/{name}.png"),
                ctx.localized(f"options/{{lang}}/{name}_hover.png"),
                center=center,
            )

        self.logo = Sprite(ctx.localized("options/{lang}/title.png"), center=(320, 100))
        self.fullscreen_button = button("fullscreen", (LABEL_X, 190))
        self.volume_button = button("volume", (LABEL_X, 240))
        self.language_button = button("language", (LABEL_X, 290))
        self.reset_button = button("reset_scores", (LABEL_X, 340))
        self.apply_button = button("apply", (config.SCREEN_WIDTH / 2, 390))
        self.back_button = button("back", (100, 390))
        self.buttons = [
            self.fullscreen_button,
            self.volume_button,
            self.language_button,
            self.reset_button,
            self.apply_button,
            self.back_button,
        ]
        self.yes = {
            y: Sprite(ctx.localized("options/{lang}/yes.png"), center=(VALUE_X, y))
            for y in (190, 340)
        }
        self.no = {
            y: Sprite(ctx.localized("options/{lang}/no.png"), center=(VALUE_X, y))
            for y in (190, 340)
        }
        self.flags = {
            language: Sprite(f"options/flag_{language.code}.png", center=(VALUE_X, 290))
            for language in Language
        }

    def handle_event(self, event: pygame.event.Event) -> None:
        if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
            self.done = True
            return
        if event.type != pygame.MOUSEBUTTONDOWN:
            return
        if self.fullscreen_button.pressed(event):
            self.fullscreen = not self.fullscreen
        elif self.language_button.pressed(event):
            self.language = self.language.toggled()
        elif self.reset_button.pressed(event):
            self.reset_scores = not self.reset_scores
        elif self.volume_button.pressed(event):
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
        for button in self.buttons:
            button.update()

    def draw(self, surface: pygame.Surface) -> None:
        self.board.draw(surface)
        self.logo.draw(surface)
        for button in self.buttons:
            button.draw(surface)
        self.value_text.draw(surface, self.volume, (VALUE_X, 240), centered=True)
        (self.yes if self.fullscreen else self.no)[190].draw(surface)
        self.flags[self.language].draw(surface)
        (self.yes if self.reset_scores else self.no)[340].draw(surface)
