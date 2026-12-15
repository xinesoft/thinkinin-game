"""Scene base class and the shared game context."""

from __future__ import annotations

from dataclasses import dataclass, field

import pygame

from .. import config
from ..i18n import Language, translate
from ..save import SaveData
from . import assets
from .audio import Audio
from .display import Display


class QuitGame(Exception):
    """Raised from any scene to leave the game (e.g. the window was closed)."""


class Cursor:
    """The custom mouse pointer."""

    def __init__(self) -> None:
        self.image = assets.image("common/cursor.png", colorkey=config.COLORKEY_GREEN)

    def draw(self, surface: pygame.Surface) -> None:
        surface.blit(self.image, pygame.mouse.get_pos())


@dataclass
class Context:
    """Services shared by every scene."""

    display: Display
    audio: Audio
    save: SaveData
    cursor: Cursor
    clock: pygame.time.Clock = field(default_factory=pygame.time.Clock)

    @property
    def language(self) -> Language:
        return self.save.settings.language

    def tr(self, key: str, **params: object) -> str:
        """Translate ``key`` into the current language."""
        return translate(key, self.language, **params)

    def localized(self, path: str) -> str:
        """Fill the ``{lang}`` placeholder of a language-specific asset path."""
        return path.format(lang=self.language.code)


class Scene:
    """A screen with its own loop. :meth:`run` blocks until :attr:`done` is set.

    Subclasses override :meth:`handle_event`, :meth:`update` and :meth:`draw`.
    A scene may run another scene from inside those hooks; control returns
    when the inner scene finishes.
    """

    background_color: tuple[int, int, int] = config.BACKGROUND_COLOR

    def __init__(self, ctx: Context) -> None:
        self.ctx = ctx
        self.done = False

    @property
    def cursor_visible(self) -> bool:
        return True

    def run(self) -> None:
        self.done = False
        while not self.done:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    raise QuitGame
                self.handle_event(event)
            if self.done:
                break
            self.update()
            self._render()
            self.ctx.clock.tick(config.FPS)

    def _render(self) -> None:
        surface = self.ctx.display.surface
        surface.fill(self.background_color)
        self.draw(surface)
        if self.cursor_visible:
            self.ctx.cursor.draw(surface)
        self.ctx.display.present()

    def handle_event(self, event: pygame.event.Event) -> None:
        """React to a single input event."""

    def update(self) -> None:
        """Advance state once per frame."""

    def draw(self, surface: pygame.Surface) -> None:
        """Draw the frame (the background is already cleared)."""
