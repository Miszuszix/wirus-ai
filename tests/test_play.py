"""Gra w terminalu z podanym wejściem, także z bzdurami."""

import random
from pathlib import Path

import pytest

from wirus.bots.simple import RandomBot
from wirus.cli import play
from wirus.cli.common import Quit, ask_number, default_model
from wirus.cli.text import public_move_text
from wirus.engine.cards import virus_card
from wirus.engine.moves import DISCARD, Move


def feed(monkeypatch, answers):
    """Podstawia odpowiedzi zamiast klawiatury. Po ostatniej: koniec wejścia."""
    iterator = iter(answers)

    def fake_input(_question=""):
        try:
            return next(iterator)
        except StopIteration:
            raise EOFError from None

    monkeypatch.setattr("builtins.input", fake_input)


def test_ask_number_repeats_after_garbage(monkeypatch, capsys):
    feed(monkeypatch, ["", "abc", "-1", "0", "99", "²", "1.5", " 3 "])
    assert ask_number("? ", 1, 5) == 3
    assert capsys.readouterr().out.count("Nie rozumiem") == 7


@pytest.mark.parametrize("answers", [["q"], ["koniec"], []])
def test_quit(monkeypatch, answers):
    feed(monkeypatch, answers)
    with pytest.raises(Quit):
        ask_number("? ", 1, 5)


@pytest.mark.parametrize("players, seed", [(2, 0), (2, 1), (2, 2), (3, 3), (6, 4)])
def test_whole_game_with_garbage_input(monkeypatch, capsys, players, seed):
    # Co drugi wpis to bzdura, reszta to losowe numery (za duże są odrzucane).
    rng = random.Random(seed)

    def fake_input(_question=""):
        return rng.choice(["x", "", "999", str(rng.randint(1, 12)), str(rng.randint(1, 12))])

    monkeypatch.setattr("builtins.input", fake_input)
    names = ["Ty"] + [f"Bot {number}" for number in range(1, players)]
    play.play_one_game(RandomBot(rng), names, random.Random(seed), lambda: None)
    text = capsys.readouterr().out
    assert "Wygrywa" in text
    assert "zdrowe 4/4" in text


def test_opponent_discard_stays_hidden():
    text = public_move_text(Move(DISCARD, (virus_card(0), virus_card(1))), ["Ty", "Bot"])
    assert text == "odrzuca zakryte karty: 2"


def test_default_model_depends_on_players():
    assert default_model(2) != default_model(3)
    for players in range(2, 7):
        assert Path(default_model(players)).is_file()
