"""Akcje, obserwacja i środowisko. Bez torcha, żeby testy były szybkie."""

import copy
import random

import numpy as np
import pytest
from helpers import B, G, R, W, Y, body, make_game, organ_card, vac, vir

from wirus.engine.cards import CARD_COUNTS, EPIDEMIC, TRANSPLANT
from wirus.engine.effects import apply_to_bodies, copy_bodies
from wirus.engine.game import Game, sample_game
from wirus.engine.moves import DRAW, Move
from wirus.rl.actions import NUM_ACTIONS, Decision, move_path
from wirus.rl.env import WirusEnv
from wirus.rl.observation import OBSERVATION_SIZE, encode
from wirus.rl.symmetry import color_order, recolor_view


def all_moves_through_actions(view, chosen=(), sort_colors=False):
    """Wszystkie ruchy osiągalne przez kolejne akcje z maski."""
    decision = Decision(view, None, sort_colors)
    for action in chosen:
        decision.choose(action)
    if decision.move is not None:
        return [decision.move]
    moves = []
    for action in decision.options():
        moves += all_moves_through_actions(view, chosen + (action,), sort_colors)
    return moves


@pytest.mark.parametrize("sort_colors", [False, True])
@pytest.mark.parametrize("num_players, switch", [(2, False), (2, True), (3, False), (6, True)])
def test_mask_is_exactly_the_legal_moves(num_players, switch, sort_colors):
    rng = random.Random(num_players)
    for _ in range(4):
        game = Game(num_players, rng, organ_on_opponent=switch)
        while game.winner is None and game.turns < 150:
            legal = game.legal_moves()
            reached = all_moves_through_actions(game.view(game.current), (), sort_colors)
            assert len(reached) == len(set(reached))  # jedna droga do każdego ruchu
            assert set(reached) == set(legal)
            game.play(rng.choice(legal))


def test_multi_step_moves():
    mine = body(R=(vir(R),), G=(vir(W),), B=(vac(B),))
    game = make_game([mine, body(R=(), Y=())], [[EPIDEMIC, TRANSPLANT], [organ_card(R)] * 3])
    view = game.view(0)
    assert set(all_moves_through_actions(view)) == set(game.legal_moves())
    assert max(len(move_path(move, view)) for move in game.legal_moves()) == 3


def test_paths_fit_in_action_space():
    rng = random.Random(1)
    game = Game(6, rng, organ_on_opponent=True)
    while game.winner is None:
        view = game.view(game.current)
        for move in game.legal_moves():
            assert all(0 <= action < NUM_ACTIONS for action in move_path(move, view))
        game.play(rng.choice(game.legal_moves()))


@pytest.mark.parametrize("num_players", [2, 4])
def test_observation_does_not_reveal_hidden_cards(num_players):
    rng = random.Random(9)
    checked = 0
    for _ in range(5):
        game = Game(num_players, rng)
        while game.winner is None and game.turns < 200:
            player = game.current
            view = game.view(player)
            original = encode(Decision(view))
            # Podmieniamy wszystko, czego gracz nie widzi: ręce, talię, zakryty stos.
            other = sample_game(view, random.Random(game.turns))
            assert np.array_equal(original, encode(Decision(other.view(player))))
            checked += other.deck != game.deck
            game.play(rng.choice(game.legal_moves()))
    assert checked > 100


def test_observation_size_and_empty_seats():
    game = Game(2, random.Random(0))
    obs = encode(Decision(game.view(game.current)))
    assert obs.shape == (OBSERVATION_SIZE,)
    assert not obs[2 * 42 : 6 * 42].any()  # miejsca graczy 3-6 puste


def test_observation_is_relative_to_player():
    # Ten sam stół widziany z obu stron: gracze zamieniają się miejscami.
    a, b = body(R=()), body(G=(vac(G),), W=(vir(Y),))
    hand = [vir(B), vir(B), vac(B)]
    first = make_game([a, b], [hand, [organ_card(R)] * 3], current=0)
    second = make_game([b, a], [[organ_card(R)] * 3, hand], current=1)
    assert np.array_equal(encode(Decision(first.view(0))), encode(Decision(second.view(1))))


def test_env_reward_matches_winner():
    env = WirusEnv(opponents=(("rules", 1.0), ("random", 1.0)), seed=3)
    rng = random.Random(0)
    results = {1.0: 0, -1.0: 0}
    for _ in range(80):
        obs, _ = env.reset()
        done = False
        while not done:
            assert obs.shape == (OBSERVATION_SIZE,) and obs.max() <= 3.0
            action = rng.choice(np.flatnonzero(env.action_masks()).tolist())
            obs, reward, terminated, truncated, _ = env.step(action)
            done = terminated or truncated
            if not done:
                assert reward == 0.0
                assert env.game.current == env.agent
        if terminated:
            assert reward == (1.0 if env.game.winner == env.agent else -1.0)
            results[reward] += 1
    # Przegrana pada zwykle w turze przeciwnika i musi dotrzeć do agenta.
    assert results[1.0] > 5 and results[-1.0] > 40


def test_env_is_reproducible():
    def run():
        env = WirusEnv(seed=5)
        obs, _ = env.reset(seed=11)
        total = [obs.sum()]
        for _ in range(30):
            action = int(np.flatnonzero(env.action_masks())[0])
            obs, _, terminated, truncated, _ = env.step(action)
            total.append(obs.sum())
            if terminated or truncated:
                env.reset()
        return total

    assert run() == run()


def test_env_rejects_illegal_action():
    env = WirusEnv(seed=1)
    env.reset()
    illegal = int(np.flatnonzero(~env.action_masks())[0])
    with pytest.raises(ValueError):
        env.step(illegal)


def table_after(view, move):
    """Stół i ręka po ruchu, zapisane tak, jak widzi je sieć z sortowaniem kolorów."""
    after = copy.copy(view)
    after.bodies = copy_bodies(view.bodies)
    apply_to_bodies(after.bodies, view.player, move)
    after.hand = list(view.hand)
    for card in move.cards:
        after.hand.remove(card)
    order = color_order(after)
    return encode(Decision(recolor_view(after, order), [Move(DRAW, ())]))


def test_sorted_colors_hide_color_names():
    # Losowa zamiana nazw kolorów nie zmienia tego, co widzi sieć, a wybrana
    # akcja oznacza ten sam ruch, tylko w innych kolorach.
    rng = random.Random(4)
    for _ in range(20):
        game = Game(rng.choice([2, 3]), rng)
        while game.winner is None and game.turns < 60:
            view = game.view(game.current)
            order = [0, 1, 2, 3]
            rng.shuffle(order)
            order.append(4)
            renamed = recolor_view(view, order)
            one, two = Decision(view, None, True), Decision(renamed, None, True)
            assert np.array_equal(encode(one), encode(two))
            assert one.options() == two.options()
            for (path1, move1), (path2, move2) in zip(
                sorted(one.candidates), sorted(two.candidates), strict=True
            ):
                assert path1 == path2
                assert np.array_equal(table_after(view, move1), table_after(renamed, move2))
            game.play(rng.choice(game.legal_moves()))


def test_all_counts_positive():
    assert min(CARD_COUNTS) > 0  # dzielimy przez nie w obserwacji
