import os
import sys

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
os.chdir(ROOT)  # the word list is loaded by relative path

from guesser import Guesser  # noqa: E402
from wordle import Wordle  # noqa: E402


@pytest.fixture
def guesser():
    return Guesser('console')


@pytest.mark.parametrize("guess,target,expected", [
    ("slump", "crane", "+++++"),
    ("arose", "later", "--++-"),
    ("speed", "abide", "++-+-"),   # abide has one e: only the first e is yellow
    ("eerie", "speed", "--+++"),   # speed has two e: the third e is grey,
])
def test_pattern(guesser, guess, target, expected):
    assert guesser.get_pattern(guess, target) == expected


def test_pattern_agrees_with_game(guesser):
    """The solver's model of the feedback must match what the game actually returns."""
    w = Wordle()
    for target in guesser.word_list[::97]:
        w._word = target
        for guess in guesser.word_list[::131]:
            if guess != target:
                assert guesser.get_pattern(guess, target) == w.get_matches(guess)


def test_target_always_survives_filtering(guesser):
    for target in guesser.word_list[::50]:
        for guess in ("arose", "until", "pygmy"):
            pattern = guesser.get_pattern(guess, target)
            assert guesser.word_matches(target, guess, pattern)


def test_solves_a_word(guesser):
    w = Wordle()
    w._word = "light"
    result = '+++++'
    for _ in range(6):
        guess = guesser.get_guess(result)
        result, _ = w.check_guess(guess)
        if result == "light":
            break
    assert result == "light"
