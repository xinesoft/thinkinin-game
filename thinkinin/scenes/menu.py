"""The main menu."""

from __future__ import annotations

import pygame

from .. import config, web
from ..engine.graphics import Sprite
from ..engine.scene import Context, Flow, Scene
from ..engine.ui import Button, Mascot, SpeechBubble, Typewriter, board_background
from .exam import ExamScene
from .options import OptionsScene
from .practice import PracticeScene

FIRST_BUTTON_Y = 318
BUTTON_SPACING = 86


class MenuScene(Scene):
    def __init__(self, ctx: Context) -> None:
        super().__init__(ctx)
        self.board = board_background()
        self.logo = Sprite("menu/title.png", center=(config.CENTER_X, config.TITLE_Y + 20))
        self.bubble = SpeechBubble()
        self.mascot = Mascot()
        self.hint = Typewriter()
        self.load_localized()

    def load_localized(self) -> None:
        """(Re)build everything that depends on the language."""
        self.language = self.ctx.language
        entries: list[tuple[str, str, Flow]] = [
            ("practice", "menu.practice", self.open_practice),
            ("exam", "menu.exam", self.open_exam),
            ("options", "menu.options", self.open_options),
        ]
        if not web.IS_WEB:  # a web page can't close itself
            entries.append(("quit", "menu.quit", self.quit))
        self.entries = [
            (
                Button(
                    self.ctx,
                    self.ctx.localized(f"menu/{{lang}}/{name}.png"),
                    self.ctx.localized(f"menu/{{lang}}/{name}_hover.png"),
                    center=(config.CENTER_X, FIRST_BUTTON_Y + index * BUTTON_SPACING),
                    scale=config.TOUCH_SCALE,
                ),
                hint_key,
                action,
            )
            for index, (name, hint_key, action) in enumerate(entries)
        ]
        self.hovered: Button | None = None
        self.hint.reset(self.ctx.tr("menu.welcome"))

    async def run(self) -> None:
        self.ctx.audio.play_menu_theme()
        await super().run()

    def handle_event(self, event: pygame.event.Event) -> None:
        if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
            self.done = True
            return
        for button, _, action in self.entries:
            if button.clicked(event):
                self.start(action)
                break

    async def open_practice(self) -> None:
        self.ctx.audio.play(config.SOUND_CLICK)
        await PracticeScene(self.ctx).run()
        self.ctx.audio.play(config.SOUND_CLICK)

    async def open_exam(self) -> None:
        self.ctx.audio.play(config.SOUND_CLICK)
        await ExamScene(self.ctx).run()
        self.ctx.audio.play(config.SOUND_CLICK)

    async def open_options(self) -> None:
        self.ctx.audio.play(config.SOUND_CLICK)
        await OptionsScene(self.ctx).run()
        if self.ctx.language != self.language:
            self.load_localized()

    async def quit(self) -> None:
        self.done = True

    def update(self) -> None:
        hovered = None
        for button, _, _ in self.entries:
            button.update()
            if button.hovered:
                hovered = button
        if hovered is not self.hovered and not self.ctx.using_touch:
            # With a mouse, the snail explains whatever the pointer is over.
            key = next((k for b, k, _ in self.entries if b is hovered), "menu.welcome")
            self.hint.reset(self.ctx.tr(key))
        self.hovered = hovered

    def draw(self, surface: pygame.Surface) -> None:
        self.board.draw(surface)
        self.logo.draw(surface)
        for button, _, _ in self.entries:
            button.draw(surface)
        message = self.hint.next_frame()
        self.bubble.draw(surface, message)
        self.mascot.draw(surface, talking=len(message) < len(self.hint.text))
