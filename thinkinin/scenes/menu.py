"""The main menu."""

from __future__ import annotations

from collections.abc import Callable

import pygame

from .. import config
from ..engine.graphics import Sprite, Text
from ..engine.scene import Context, Scene
from ..engine.ui import Button, Mascot, Typewriter, board_background, speech_bubble
from .exam import ExamScene
from .options import OptionsScene
from .practice import PracticeScene

HINT_POSITION = (315, 190)


class MenuScene(Scene):
    def __init__(self, ctx: Context) -> None:
        super().__init__(ctx)
        self.board = board_background()
        self.logo = Sprite("menu/logo.png", center=(config.SCREEN_WIDTH // 2, 100))
        self.bubble = speech_bubble()
        self.mascot = Mascot()
        self.hint_text = Text(config.UI_FONT, 12, config.WHITE)
        self.hint = Typewriter()
        self.load_localized()

    def load_localized(self) -> None:
        """(Re)build everything that depends on the language."""
        self.language = self.ctx.language
        x, y = config.SCREEN_WIDTH // 2 - 125, config.SCREEN_HEIGHT // 2
        entries: list[tuple[str, str, Callable[[], None]]] = [
            ("practicas", "menu.practice", self.open_practice),
            ("examen", "menu.exam", self.open_exam),
            ("opciones", "menu.options", self.open_options),
            ("salir", "menu.quit", self.quit),
        ]
        self.entries = [
            (
                Button(
                    self.ctx,
                    self.ctx.localized(f"menu/{{lang}}/b{name}1.png"),
                    self.ctx.localized(f"menu/{{lang}}/b{name}2.png"),
                    center=(x, y + index * 50),
                ),
                hint_key,
                action,
            )
            for index, (name, hint_key, action) in enumerate(entries)
        ]
        self.hovered: Button | None = None

    def run(self) -> None:
        self.ctx.audio.play_menu_theme()
        super().run()

    def handle_event(self, event: pygame.event.Event) -> None:
        if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
            self.quit()
            return
        for button, _, action in self.entries:
            if button.clicked(event):
                action()
                break

    def open_practice(self) -> None:
        self.ctx.audio.play(config.SOUND_CLICK)
        PracticeScene(self.ctx).run()
        self.ctx.audio.play(config.SOUND_CLICK)

    def open_exam(self) -> None:
        self.ctx.audio.play(config.SOUND_CLICK)
        ExamScene(self.ctx).run()
        self.ctx.audio.play(config.SOUND_CLICK)

    def open_options(self) -> None:
        self.ctx.audio.play(config.SOUND_CLICK)
        OptionsScene(self.ctx).run()
        if self.ctx.language != self.language:
            self.load_localized()

    def quit(self) -> None:
        self.done = True

    def update(self) -> None:
        hovered = None
        for button, hint_key, _ in self.entries:
            button.update()
            if button.hovered:
                hovered = button
                if self.hovered is not button:
                    self.hint.reset(self.ctx.tr(hint_key))
        self.hovered = hovered

    def draw(self, surface: pygame.Surface) -> None:
        self.board.draw(surface)
        self.logo.draw(surface)
        self.bubble.draw(surface)
        self.mascot.draw(surface, talking=self.hovered is not None)
        for button, _, _ in self.entries:
            button.draw(surface)
        if self.hovered:
            self.hint_text.draw(surface, self.hint.next_frame(), HINT_POSITION)
