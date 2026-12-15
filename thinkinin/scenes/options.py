"""Options: fullscreen, volume, language and resetting saved scores.

Changes are only applied (and saved) when the player presses "Apply".
"""

from __future__ import annotations

import pygame

from .. import config
from ..engine.graphics import Sprite, Text
from ..engine.scene import Context, Scene
from ..engine.ui import Button, board_background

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

        def button(
            name: str, center: tuple[float, float], normal: str = "0", hover: str = "1"
        ) -> Button:
            return Button(
                ctx,
                ctx.localized(f"opciones/{{lang}}/{name}{normal}.png"),
                ctx.localized(f"opciones/{{lang}}/{name}{hover}.png"),
                center=center,
            )

        self.logo = Sprite(ctx.localized("opciones/{lang}/logo.png"), center=(320, 100))
        self.fullscreen_button = button("pcompleta", (LABEL_X, 190), "1", "2")
        self.volume_button = button("volumen", (LABEL_X, 240))
        self.language_button = button("lenguaje", (LABEL_X, 290))
        self.reset_button = button("bdatos", (LABEL_X, 340))
        self.apply_button = button("aplicar", (config.SCREEN_WIDTH / 2, 390))
        self.back_button = button("volver", (100, 390))
        self.buttons = [
            self.fullscreen_button,
            self.volume_button,
            self.language_button,
            self.reset_button,
            self.apply_button,
            self.back_button,
        ]
        self.yes = {
            y: Sprite(ctx.localized("opciones/{lang}/si.png"), center=(VALUE_X, y))
            for y in (190, 340)
        }
        self.no = {
            y: Sprite(ctx.localized("opciones/{lang}/no.png"), center=(VALUE_X, y))
            for y in (190, 340)
        }
        self.flags = [
            Sprite("opciones/espanol.png", center=(VALUE_X, 290)),
            Sprite("opciones/ingles.png", center=(VALUE_X, 290)),
        ]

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
                self.volume = min(100, self.volume + VOLUME_STEP)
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
