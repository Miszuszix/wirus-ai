"""Boty bez uczenia, liczenie wyników i podgląd partii."""

import os
import random
from concurrent.futures.process import BrokenProcessPool

import pytest
from helpers import B, G, R, Y, body, make_game, organ_card, vac, vir

from wirus.bots.arena import confidence_interval, play_match, run_jobs
from wirus.bots.simple import RuleBot
from wirus.cli.watch import show_game
from wirus.engine.moves import DISCARD, PLAY_ORGAN, PLAY_VIRUS

FILL = [organ_card(R)] * 3


def rule_move(game):
    view = game.view(game.current)
    return RuleBot(random.Random(0)).choose(view, view.legal_moves())


def test_rule_bot_takes_the_win():
    mine = body(R=(), G=(), B=())
    game = make_game([mine, body()], [[organ_card(Y), vac(R), vir(R)], FILL])
    assert rule_move(game).kind == PLAY_ORGAN


def test_rule_bot_stops_opponent():
    game = make_game([body(), body(R=(), G=(), B=())], [[vir(B), vir(Y), vir(Y)], FILL])
    move = rule_move(game)
    assert move.kind == PLAY_VIRUS and move.targets == ((1, B),)


def test_rule_bot_discards_useless_cards():
    mine = body(R=(vac(R), vac(R)))
    game = make_game([mine, body()], [[organ_card(R), organ_card(R), vac(R)], [vir(G)] * 3])
    assert rule_move(game).kind == DISCARD


def test_bots_do_not_change_bodies():
    game = make_game([body(R=()), body(G=())], [[vir(G), vac(R), vir(R)], FILL])
    before = [list(b) for b in game.bodies]
    rule_move(game)
    assert game.bodies == before


def test_match_counts_every_game():
    wins, unfinished = play_match(["rules", "random", "random"], 60, seed=5, processes=1)
    assert sum(wins) + unfinished == 60
    assert wins[0] > wins[1] and wins[0] > wins[2]


def test_confidence_interval():
    low, high = confidence_interval(500, 1000)
    assert abs(low - 0.469) < 0.001 and abs(high - 0.531) < 0.001


def test_watch_prints_whole_game(capsys):
    show_game(["rules", "random"], seed=3)
    text = capsys.readouterr().out
    assert "Tura 1," in text
    assert "Wygrywa Gracz" in text


def test_dead_process_gives_an_error_instead_of_waiting():
    # Tak zawiesił się trening próbny: proces oceny padł, a program czekał godzinę.
    with pytest.raises(BrokenProcessPool):
        run_jobs(os._exit, [1, 1], 2)
