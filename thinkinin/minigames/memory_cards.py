"""Memorize Cards: study six pairs for three seconds, then match them face down."""

from __future__ import annotations

import random

import pygame

from .. import config
from ..engine import assets
from ..engine.graphics import Sprite
from ..engine.scene import Context
from ..engine.timer import Timer
from ..engine.ui import is_left_click
from .base import MiniGame
from .widgets import (
    CARD_BACK,
    CARD_FACES,
    CARD_SCALE,
    Card,
    card_image,
    layout_grid,
    random_deck,
)


class MemoryCards(MiniGame):
    key = "memory_cards"
    exam_target = 10

    PAIRS = 6
    COLUMNS = 3
    GRID_CENTER = (config.CENTER_X, 570)
    PREVIEW_SECONDS = 3
    MISMATCH_MS = 500

    def __init__(self, ctx: Context) -> None:
        super().__init__(ctx)
        self.back = pygame.transform.smoothscale_by(assets.image(CARD_BACK), CARD_SCALE)
        self.preview_digits = {
            n: Sprite(f"cards/preview_{n}.png", center=(config.CENTER_X, 270))
            for n in range(1, self.PREVIEW_SECONDS + 1)
        }
        self.preview_timer = Timer(self.PREVIEW_SECONDS * 1000)
        self.cards: list[Card] = []
        self.flipped: list[Card] = []
        self.check_timer: Timer | None = None

    @property
    def previewing(self) -> bool:
        return not self.preview_timer.expired

    def on_start(self) -> None:
        self.new_board()

    def new_board(self) -> None:
        deck = random_deck()
        faces = random.sample(range(CARD_FACES), self.PAIRS)
        self.cards = [
            Card(card_image(deck, face), pair_id)
            for pair_id, face in enumerate(faces)
            for _ in range(2)
        ]
        random.shuffle(self.cards)
        layout_grid([card.sprite for card in self.cards], self.COLUMNS, self.GRID_CENTER)
        self.flipped = []
        self.check_timer = None
        self.preview_timer.restart()

    def clock_running(self) -> bool:
        return not self.previewing

    def on_event(self, event: pygame.event.Event) -> None:
        if not is_left_click(event) or self.previewing or len(self.flipped) >= 2:
            return
        card = next((c for c in self.cards if c.contains(event.pos)), None)
        if card is None or card in self.flipped:
            return
        self.flipped.append(card)
        if len(self.flipped) == 2:
            self.check_timer = Timer(self.MISMATCH_MS)

    def on_update(self) -> None:
        for card in self.cards:
            card.update_hover(self.ctx, enabled=not self.previewing, sound=False)
        if self.check_timer and self.check_timer.expired:
            first, second = self.flipped
            if first.id == second.id:
                self.cards.remove(first)
                self.cards.remove(second)
            self.flipped = []
            self.check_timer = None
            if not self.cards:
                self.score += 1
                self.new_board()

    def draw_game(self, surface: pygame.Surface) -> None:
        if not self.started:
            return
        for card in self.cards:
            card.draw(surface)
            if not self.previewing and card not in self.flipped:
                surface.blit(self.back, card.sprite.rect)
        if self.previewing:
            remaining = self.PREVIEW_SECONDS - self.preview_timer.elapsed_ms // 1000
            self.preview_digits[max(1, remaining)].draw(surface)
