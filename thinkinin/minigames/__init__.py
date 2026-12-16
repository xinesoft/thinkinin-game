"""The ten timed mini-games, in the order shown on the practice screen."""

from __future__ import annotations

from ..engine.scene import Context
from .algebra import Algebra
from .base import MiniGame, RoundResult
from .coins import Coins
from .find_pair import FindPair
from .logic import Logic
from .memorize_number import MemorizeNumber
from .memory_cards import MemoryCards
from .money import Money
from .odd_one_out import OddOneOut
from .signs import Signs
from .simon import Simon

# Order matters: it matches the practice screen icons (images/practice/icons/1.png ... 10.png).
GAMES: tuple[type[MiniGame], ...] = (
    Algebra,
    Signs,
    Money,
    Coins,
    Logic,
    FindPair,
    OddOneOut,
    MemorizeNumber,
    MemoryCards,
    Simon,
)


async def play_round(ctx: Context, game: type[MiniGame]) -> RoundResult:
    """Play one round, pausing the menu theme while the game music plays."""
    ctx.audio.fade_menu_theme()
    result = await game(ctx).play()
    ctx.audio.stop_music()
    ctx.audio.play_menu_theme()
    return result


__all__ = ["GAMES", "MiniGame", "RoundResult", "play_round"]
