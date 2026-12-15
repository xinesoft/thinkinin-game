"""Millisecond timers based on pygame's clock."""

from __future__ import annotations

import pygame


class Timer:
    """Measures time since it was (re)started and reports when ``duration_ms`` has passed."""

    def __init__(self, duration_ms: int) -> None:
        self.duration_ms = duration_ms
        self.start_ms = 0
        self.restart()

    def restart(self) -> None:
        self.start_ms = pygame.time.get_ticks()

    @property
    def elapsed_ms(self) -> int:
        return pygame.time.get_ticks() - self.start_ms

    @property
    def expired(self) -> bool:
        return self.elapsed_ms >= self.duration_ms

    def cycle(self) -> bool:
        """Return True and restart if expired; useful for periodic ticks."""
        if self.expired:
            self.restart()
            return True
        return False
