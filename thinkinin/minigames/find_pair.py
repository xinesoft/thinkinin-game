"""Find the Pair: among twelve cards, click the only two that match."""

from __future__ import annotations

import random

import pygame

from .. import config
from ..engine.scene import Context
from ..engine.timer import Timer
from ..engine.ui import is_left_click
from .base import MiniGame
from .widgets import CARD_FACES, Card, card_image, layout_grid, random_deck

PAIR_ID = 0


class FindPair(MiniGame):
    key = "find_pair"
    exam_target = 20

    CARD_COUNT = 12
    COLUMNS = 4
    GRID_CENTER = (config.CENTER_X, 520)
    JUDGE_DELAY_MS = 200

    def __init__(self, ctx: Context) -> None:
        super().__init__(ctx)
        self.cards: list[Card] = []
        self.picked: list[int] = []
        self.judge_timer: Timer | None = None
        self.new_question()

    def new_question(self) -> None:
        deck = random_deck()
        pair_face, *other_faces = random.sample(range(CARD_FACES), self.CARD_COUNT - 1)
        self.cards = [Card(card_image(deck, pair_face), PAIR_ID) for _ in range(2)]
        self.cards += [
            Card(card_image(deck, face), card_id)
            for card_id, face in enumerate(other_faces, start=PAIR_ID + 1)
        ]
        random.shuffle(self.cards)
        layout_grid([card.sprite for card in self.cards], self.COLUMNS, self.GRID_CENTER)
        self.picked = []
        self.judge_timer = None

    def on_event(self, event: pygame.event.Event) -> None:
        if not is_left_click(event) or len(self.picked) >= 2:
            return
        card = next((c for c in self.cards if c.contains(event.pos)), None)
        if card is None:
            return
        self.ctx.audio.play(config.SOUND_CLICK)
        self.cards.remove(card)
        self.picked.append(card.id)
        if len(self.picked) == 2:
            self.judge_timer = Timer(self.JUDGE_DELAY_MS)

    def on_update(self) -> None:
        for card in self.cards:
            card.update_hover(self.ctx)
        if self.judge_timer and self.judge_timer.expired:
            self.reward(all(card_id == PAIR_ID for card_id in self.picked))
            self.new_question()

    def draw_game(self, surface: pygame.Surface) -> None:
        if self.started:
            for card in self.cards:
                card.draw(surface)
