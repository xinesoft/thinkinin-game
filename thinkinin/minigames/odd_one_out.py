"""Find the Odd One: every card has a twin except one; click it."""

from __future__ import annotations

import random

import pygame

from .. import config
from ..engine.scene import Context
from ..engine.timer import Timer
from ..engine.ui import is_left_click
from .base import MiniGame
from .widgets import CARD_FACES, Card, card_image, layout_grid, random_deck

ODD_ID = 0


class OddOneOut(MiniGame):
    key = "odd_one_out"
    exam_target = 20

    HARD_ABOVE_SCORE = 6
    # (cards, columns, center of the grid)
    EASY_LAYOUT = (9, 3, (config.CENTER_X, 520))
    HARD_LAYOUT = (15, 3, (config.CENTER_X, 560))
    JUDGE_DELAY_MS = 300

    def __init__(self, ctx: Context) -> None:
        super().__init__(ctx)
        self.cards: list[Card] = []
        self.picked_id: int | None = None
        self.judge_timer: Timer | None = None
        self.new_question()

    def new_question(self) -> None:
        hard = self.score > self.HARD_ABOVE_SCORE
        count, columns, center = self.HARD_LAYOUT if hard else self.EASY_LAYOUT
        deck = random_deck()
        odd_face, *paired_faces = random.sample(range(CARD_FACES), count // 2 + 1)
        self.cards = [Card(card_image(deck, odd_face), ODD_ID)]
        for card_id, face in enumerate(paired_faces, start=ODD_ID + 1):
            self.cards += [Card(card_image(deck, face), card_id) for _ in range(2)]
        random.shuffle(self.cards)
        layout_grid([card.sprite for card in self.cards], columns, center)
        self.picked_id = None
        self.judge_timer = None

    def on_event(self, event: pygame.event.Event) -> None:
        if not is_left_click(event) or self.judge_timer is not None:
            return
        card = next((c for c in self.cards if c.contains(event.pos)), None)
        if card is None:
            return
        self.ctx.audio.play(config.SOUND_CLICK)
        self.cards.remove(card)
        self.picked_id = card.id
        self.judge_timer = Timer(self.JUDGE_DELAY_MS)

    def on_update(self) -> None:
        for card in self.cards:
            card.update_hover(self.ctx)
        if self.judge_timer and self.judge_timer.expired:
            self.reward(self.picked_id == ODD_ID)
            self.new_question()

    def draw_game(self, surface: pygame.Surface) -> None:
        if self.started:
            for card in self.cards:
                card.draw(surface)
