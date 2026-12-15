from __future__ import annotations

import random

import pytest

from thinkinin.i18n import Language
from thinkinin.minigames import GAMES
from thinkinin.minigames.algebra import evaluate, one_operation, two_operations
from thinkinin.minigames.widgets import CLEAR, ENTER, AnswerInput
from thinkinin.save import SaveData


@pytest.mark.parametrize(
    ("expression", "expected"),
    [
        ((3, "+", 2, "x", 4), 11),
        ((3, "x", 2, "+", 4), 10),
        ((9, "-", 2, "-", 3), 4),
        ((2, "x", 3, "x", 4), 24),
        ((10, "-", 2, "x", 3), 4),
    ],
)
def test_evaluate_respects_operator_precedence(expression, expected):
    assert evaluate(*expression) == expected


def test_generated_questions_have_whole_results():
    random.seed(1)
    for _ in range(500):
        terms, result = one_operation()
        a, op, b = terms
        if op == ":":
            assert a % b == 0 and result == a // b
        terms, result = two_operations()
        assert isinstance(result, int)


def test_answer_input():
    answer = AnswerInput(max_length=2, placeholder="?")
    assert answer.display == "?"
    assert not answer.press("1")
    answer.press("2")
    answer.press("3")  # ignored: too long
    assert answer.value == "12"
    answer.press(CLEAR)
    assert answer.display == "?"
    assert answer.press(ENTER)


def test_exam_points_are_capped():
    for game in GAMES:
        assert game.exam_points(0) == 0
        assert game.exam_points(game.exam_target) == pytest.approx(2.0)
        assert game.exam_points(game.exam_target * 3) == pytest.approx(2.0)


def test_game_keys_are_unique():
    assert len({game.key for game in GAMES}) == len(GAMES) == 10


def test_save_round_trip(tmp_path):
    path = tmp_path / "nested" / "save.json"
    save = SaveData.load(path)
    assert save.settings.language is Language.SPANISH
    save.settings.language = Language.ENGLISH
    save.settings.volume = 70
    assert save.submit_score("algebra", 12)
    assert not save.submit_score("algebra", 12)
    save.set_exam_record(7.5, "alice")

    loaded = SaveData.load(path)
    assert loaded.settings.language is Language.ENGLISH
    assert loaded.settings.volume == 70
    assert loaded.high_score("algebra") == 12
    assert loaded.exam_record.name == "alice"

    loaded.reset_scores()
    assert SaveData.load(path).high_score("algebra") == 0


def test_corrupt_save_falls_back_to_defaults(tmp_path):
    path = tmp_path / "save.json"
    path.write_text("not json")
    assert SaveData.load(path).settings.volume == 100
