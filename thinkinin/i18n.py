"""User-facing strings in Spanish and English.

Text baked into images is selected by language index in the asset paths
(e.g. ``images/menu/0/...`` for Spanish), so :class:`Language` values must
match those directory names.

Some labels keep the original game's odd capitalization ("TiEmpo",
"ScorE") and leading spaces: the chalk font renders a nicer capital E, and
the spaces right-align the shorter English labels with the Spanish ones.
"""

from __future__ import annotations

from enum import IntEnum


class Language(IntEnum):
    SPANISH = 0
    ENGLISH = 1

    def toggled(self) -> Language:
        return Language.ENGLISH if self is Language.SPANISH else Language.SPANISH


_STRINGS: dict[str, tuple[str, str]] = {
    # Intro
    "intro.presents": ("PRESENTA...", "PRESENTS..."),
    # Main menu hints
    "menu.practice": ("Aumente su puntuación practicando.", "Increase your score by practicing."),
    "menu.exam": ("Examen con 5 pruebas al azar.", "Exam with 5 random tests."),
    "menu.options": ("Configure las opciones del juego.", "Set the game options."),
    "menu.quit": ("¿ Quiere salir del juego ?", "Do you want to leave the game?"),
    # Practice
    "practice.best_score": ("Puntuación Máxima : ", "Best Score : "),
    "practice.back": ("Vuelve al menu principal.", "Return to the main menu."),
    # Exam
    "exam.intro": (
        "Demuestra los conocimientos que has adquirido.",
        "Show the knowledge you have acquired.",
    ),
    "exam.best_header": (
        "Mejor Alumno :                        Puntuación : ",
        "Best Student :                           Score : ",
    ),
    "exam.test_number": ("Prueba Nº {number} : ", "  Test No {number} : "),
    # Mini-game HUD
    "hud.score": ("Puntuacion:", "  ScorE:"),
    "hud.time": ("TiEmpo:", " TimE:"),
    "hud.result": ("Resultado:", "  REsult:"),
    "hud.score_wide": ("Puntuacion:", "     ScorE:"),
    "hud.time_wide": ("TiEmpo:", "  TimE:"),
    # Mini-game titles
    "game.algebra.title": ("Algebra", "Algebra"),
    "game.signs.title": ("Signo", "Sign"),
    "game.money.title": ("Contar Dinero", "Count Money"),
    "game.coins.title": ("Contar Monedas", "Count Coins"),
    "game.logic.title": ("Lógica", "Logic"),
    "game.find_pair.title": ("Buscar Pareja", "Find the Pair"),
    "game.odd_one_out.title": ("Buscar Única", "Find the Odd One"),
    "game.memorize_number.title": ("Memorizar Número", "Memorize Number"),
    "game.memory_cards.title": ("Memorizar Fichas", "Memorize Cards"),
    "game.simon.title": ("Simón", "Simon"),
    # Mini-game descriptions
    "game.algebra.description": (
        "Haz las siguientes operaciones.",
        "Solve the following operations.",
    ),
    "game.signs.description": (
        "Pulsa en el signo correspondiente.",
        "Press the matching sign.",
    ),
    "game.money.description": (
        "Escoge el grupo con mas dinero.",
        "Choose the group with more money.",
    ),
    "game.coins.description": ("¿ Cuánto dinero hay ?", "How much money is there?"),
    "game.logic.description": (
        "Acierta que numero va en la casilla.",
        "Guess which number goes in the square.",
    ),
    "game.find_pair.description": (
        "Pulsa la única pareja de cartas.",
        "Press the only pair of cards.",
    ),
    "game.odd_one_out.description": (
        "Pulsa la carta que no tenga pareja.",
        "Press the card that has no pair.",
    ),
    "game.memorize_number.description": (
        "Memoriza el numero en poco tiempo.",
        "Memorize the number in a short time.",
    ),
    "game.memory_cards.description": (
        "Memoriza las cartas en 3 segundos.",
        "Memorize the cards in 3 seconds.",
    ),
    "game.simon.description": (
        "Memoriza la secuencia de colores.",
        "Memorize the color sequence.",
    ),
}


def translate(key: str, language: Language, **params: object) -> str:
    """Return the string for ``key`` in ``language``, formatted with ``params``."""
    text = _STRINGS[key][language]
    return text.format(**params) if params else text
