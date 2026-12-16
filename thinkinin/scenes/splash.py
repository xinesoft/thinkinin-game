"""Timed splash screens shown when the game starts and ends."""

from __future__ import annotations

import pygame

from .. import config
from ..engine.graphics import Sprite, Text
from ..engine.scene import Context, Scene
from ..engine.timer import Timer

LOGO_CENTER = (config.SCREEN_WIDTH // 2, round(config.SCREEN_HEIGHT / 2.5))


class SplashScene(Scene):
    """Shows an image for a fixed time."""

    def __init__(self, ctx: Context, image: str, center: tuple[int, int], duration_ms: int) -> None:
        super().__init__(ctx)
        self.image = Sprite(image, center=center)
        self.timer = Timer(duration_ms)

    async def run(self) -> None:
        self.timer.restart()
        await super().run()

    def update(self) -> None:
        if self.timer.expired:
            self.done = True

    def draw(self, surface: pygame.Surface) -> None:
        self.image.draw(surface)


class IntroScene(SplashScene):
    """The studio logo, followed by "PRESENTS..."."""

    DURATION_MS = 8000
    CAPTION_DELAY_MS = 3000

    def __init__(self, ctx: Context) -> None:
        super().__init__(ctx, "splash/studio_logo.png", LOGO_CENTER, self.DURATION_MS)
        self.caption = Text(config.CHALK_FONT, 40)

    def draw(self, surface: pygame.Surface) -> None:
        super().draw(surface)
        if self.timer.elapsed_ms >= self.CAPTION_DELAY_MS:
            self.caption.draw(surface, self.ctx.tr("intro.presents"), (350, 350))


async def play_credits(ctx: Context) -> None:
    """The closing credits, then the studio logo."""
    await SplashScene(ctx, "splash/credits.png", config.SCREEN_CENTER, 7000).run()
    await SplashScene(ctx, "splash/studio_logo.png", LOGO_CENTER, 3000).run()
