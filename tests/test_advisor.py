"""Ocena ruchów symulacjami. Zamiast sieci gra bot regułowy, więc nie trzeba modelu."""

import random

from helpers import B, G, R, Y, body, make_game, organ_card, vac, vir

from wirus.bots.simple import RuleBot
from wirus.cli.text import explain_best
from wirus.engine.moves import DISCARD, PLAY_ORGAN, PLAY_VIRUS, Move
from wirus.rl.advisor import (
    NETWORK_SAYS_YES, Advisor, MoveStats, clearly_worse, rank, simulate,
)  # fmt: skip


def make_advisor():
    advisor = Advisor.__new__(Advisor)
    advisor.processes = 1
    advisor.pool = None
    advisor.next_seed = 0
    advisor.bot = RuleBot(random.Random(0))
    return advisor


def test_winning_move_has_100_percent():
    game = make_game([body(R=(), G=(), B=()), body()], [[organ_card(Y), vac(R), vir(R)], [vir(G)] * 3])
    stats = make_advisor().evaluate(game.view(0), seconds=1, max_deals=60)
    assert stats[0].move.kind == PLAY_ORGAN
    assert stats[0].win_share == 1.0
    assert stats[0].my_healthy == 4 * stats[0].games


def test_blocking_beats_ignoring():
    # Przeciwnikowi brakuje tylko wyleczenia żółtego. Zarażenie niebieskiego
    # musi dać wyraźnie więcej wygranych niż odrzucenie zbędnej szczepionki.
    other = body(R=(), G=(), B=(), Y=(vir(Y),))
    game = make_game([body(), other], [[vir(B), vac(G), vac(G)], [vir(R)] * 3])
    bot = RuleBot(random.Random(0))
    block = Move(PLAY_VIRUS, (vir(B),), ((1, B),))
    ignore = Move(DISCARD, (vac(G),))
    wins = {
        move: sum(simulate(game.view(0), move, bot, seed)[0] for seed in range(400))
        for move in (block, ignore)
    }
    assert wins[block] > wins[ignore] + 20


def test_simulation_does_not_change_the_game():
    game = make_game([body(R=()), body(G=())], [[vir(G), vac(R), vir(B)], [organ_card(R)] * 3])
    before = ([list(b) for b in game.bodies], [list(h) for h in game.hands], list(game.deck))
    view = game.view(0)
    for move in view.legal_moves():
        simulate(view, move, RuleBot(random.Random(1)), seed=1)
    assert before == (game.bodies, game.hands, game.deck)


def test_same_seed_same_result():
    game = make_game([body(R=()), body(G=())], [[vir(G), vac(R), vir(B)], [organ_card(R)] * 3])
    view = game.view(0)
    move = view.legal_moves()[0]
    results = {simulate(view, move, RuleBot(random.Random(1)), seed=7) for _ in range(3)}
    assert len(results) == 1


def test_clearly_worse():
    best = MoveStats(None, games=1000, wins=600)
    assert clearly_worse(MoveStats(None, games=1000, wins=500), best)
    assert not clearly_worse(MoveStats(None, games=1000, wins=590), best)
    assert not clearly_worse(MoveStats(None, games=3, wins=1), best)


def test_recommendation_trusts_network_unless_simulations_are_clear():
    lucky = MoveStats("szczęśliwiec", games=400, wins=210, network=0.05)
    liked = MoveStats("ulubiony", games=400, wins=200, network=0.80)
    bad = MoveStats("odrzucony", games=60, wins=10, network=0.15)
    # Różnica 2,5 pkt proc. przy 400 partiach to szum: wygrywa zdanie sieci.
    assert [s.move for s in rank([bad, lucky, liked], [lucky, liked])] == [
        "ulubiony", "szczęśliwiec", "odrzucony",
    ]  # fmt: skip
    # Wyraźna przewaga w symulacjach przebija sieć.
    clear = MoveStats("lepszy", games=400, wins=260, network=0.01)
    assert rank([clear, liked], [clear, liked])[0].move == "lepszy"


def test_network_does_not_decide_when_it_likes_none_of_the_moves():
    # Tura 12 z partii z człowiekiem: ulubiony ruch sieci odpadł w symulacjach,
    # a o reszcie zdecydowało porównanie 0,07% z 0,0001%.
    favourite = MoveStats("odrzuca 3", games=60, wins=10, network=0.999)
    discard = MoveStats("odrzuca 2", games=1000, wins=370, network=7e-4)
    organ = MoveStats("organ", games=1000, wins=410, network=1.4e-6)
    order = rank([favourite, discard, organ], [discard, organ])
    assert [s.move for s in order] == ["organ", "odrzuca 2", "odrzuca 3"]


def test_explanation_says_who_decided():
    discard = Move(DISCARD, (vac(G),))
    organ = Move(PLAY_ORGAN, (organ_card(Y),), ((0, Y),))
    names = ["Ty", "Ala"]

    def explain(network):
        stats = [
            MoveStats(organ, games=1000, wins=410, network=network),
            MoveStats(discard, games=1000, wins=400, network=0.0),
        ]
        return explain_best(stats, names, clearly_worse, NETWORK_SAYS_YES)

    assert "najchętniej gra sieć" in explain(0.9)
    assert "najwyższy wynik" in explain(0.001)
