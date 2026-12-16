"""Scene base class and the shared game context."""

from __future__ import annotations

import asyncio
from collections.abc import Awaitable, Callable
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
    using_touch: bool = False
    """True while the player is using a touchscreen (last input was a touch)."""

    @property
    def language(self) -> Language:
        return self.save.settings.language

    def tr(self, key: str, **params: object) -> str:
        """Translate ``key`` into the current language."""
        return translate(key, self.language, **params)

    def localized(self, path: str) -> str:
        """Fill the ``{lang}`` placeholder of a language-specific asset path."""
        return path.format(lang=self.language.code)


Flow = Callable[[], Awaitable[None]]


class Scene:
    """A screen with its own loop. Awaiting :meth:`run` returns once :attr:`done` is set.

    Subclasses override :meth:`handle_event`, :meth:`update` and :meth:`draw`.
    To open another screen from an event handler, pass an async function to
    :meth:`start`; this scene pauses until it finishes.

    The loop is async so that it can yield to the browser every frame when
    running on the web (see ``pygbag``). On the desktop it runs under
    ``asyncio.run`` and behaves like an ordinary loop.
    """

    background_color: tuple[int, int, int] = config.BACKGROUND_COLOR

    def __init__(self, ctx: Context) -> None:
        self.ctx = ctx
        self.done = False
        self._pending: Flow | None = None

    @property
    def cursor_visible(self) -> bool:
        return True

    def start(self, flow: Flow) -> None:
        """Run ``flow`` (usually another scene) before this scene's next frame."""
        self._pending = flow

    async def run(self) -> None:
        self.done = False
        while not self.done:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    raise QuitGame
                self._track_input_device(event)
                self.handle_event(event)
                if self._pending:
                    break
            if self._pending:
                flow, self._pending = self._pending, None
                await flow()
                continue
            if self.done:
                break
            self.update()
            self._render()
            self.ctx.clock.tick(config.FPS)
            await asyncio.sleep(0)

    def _track_input_device(self, event: pygame.event.Event) -> None:
        if event.type in (pygame.FINGERDOWN, pygame.FINGERMOTION):
            self.ctx.using_touch = True
        elif event.type in (pygame.MOUSEMOTION, pygame.MOUSEBUTTONDOWN):
            # Touches also arrive as emulated mouse events, flagged with `touch`.
            self.ctx.using_touch = bool(getattr(event, "touch", False))

    def _render(self) -> None:
        surface = self.ctx.display.surface
        surface.fill(self.background_color)
        self.draw(surface)
        if self.cursor_visible and not self.ctx.using_touch:
            self.ctx.cursor.draw(surface)
        self.ctx.display.present()

    def handle_event(self, event: pygame.event.Event) -> None:
        """React to a single input event."""

    def update(self) -> None:
        """Advance state once per frame."""

    def draw(self, surface: pygame.Surface) -> None:
        """Draw the frame (the background is already cleared)."""
