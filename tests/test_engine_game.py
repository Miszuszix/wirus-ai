"""Rozdanie, tura, dobieranie, wiedza gracza i losowe partie."""

import random

import pytest
from helpers import B, G, R, Y, body, make_game, organ_card, vac, vir

from wirus.engine.cards import GLOVE
from wirus.engine.game import Game, check_invariants, sample_game
from wirus.engine.moves import DISCARD, PLAY_GLOVE, PLAY_VIRUS, Move


def play_random_game(num_players, seed, max_turns=5000, organ_on_opponent=False):
    """Losowa partia ze sprawdzaniem niezmienników. Zwraca partię i historię."""
    rng = random.Random(seed)
    game = Game(num_players, rng, organ_on_opponent)
    history = []
    check_invariants(game)
    while game.winner is None and game.turns < max_turns:
        move = rng.choice(game.legal_moves())
        history.append(move)
        game.play(move)
        check_invariants(game)
    return game, history


@pytest.mark.parametrize("num_players", [2, 3, 4, 5, 6])
def test_deal(num_players):
    game = Game(num_players, random.Random(1))
    assert [len(hand) for hand in game.hands] == [3] * num_players
    assert len(game.deck) == 68 - 3 * num_players
    check_invariants(game)


def test_wrong_number_of_players():
    for number in (1, 7):
        with pytest.raises(ValueError):
            Game(number, random.Random(1))


def test_random_first_player():
    starts = [Game(3, random.Random(seed)).current for seed in range(300)]
    for player in range(3):
        assert 70 < starts.count(player) < 130


def test_same_seed_same_game():
    game1, history1 = play_random_game(2, seed=5)
    game2, history2 = play_random_game(2, seed=5)
    assert history1 == history2
    assert game1.winner == game2.winner


@pytest.mark.parametrize("num_players", [2, 3, 4, 5, 6])
def test_random_games_keep_invariants(num_players):
    for seed in range(15):
        game, _ = play_random_game(num_players, seed, organ_on_opponent=seed % 3 == 0)
        assert game.winner is not None


def test_turn_draws_to_three_and_passes():
    game = make_game([body(), body()], [[vir(R), vir(G), vir(B)], [vir(R)] * 3])
    game.play(Move(DISCARD, (vir(R), vir(G))))
    assert len(game.hands[0]) == 3
    assert vir(B) in game.hands[0]
    assert game.current == 1


def test_illegal_move_raises_and_changes_nothing():
    game = make_game([body(), body()], [[vir(R), vir(G), vir(B)], [vir(R)] * 3])
    with pytest.raises(ValueError):
        game.play(Move(PLAY_VIRUS, (vir(R),), ((1, R),)))
    assert game.hands[0] == [vir(R), vir(G), vir(B)]
    check_invariants(game)


def test_deck_runs_out_while_drawing():
    game = make_game([body(), body()], [[vir(R), vir(G), vir(B)], [organ_card(R)] * 3])
    # Zostawiamy w talii jedną kartę, resztę przekładamy na stos.
    game.discard = game.deck[1:]
    game.deck = game.deck[:1]
    last_card = game.deck[0]
    game.play(Move(DISCARD, (vir(R), vir(G), vir(B))))
    check_invariants(game)
    assert last_card in game.hands[0]
    assert len(game.hands[0]) == 3
    assert game.discard == []
    # Stos (62 - 1 karty) + 3 odrzucone - 2 dobrane po tasowaniu
    assert len(game.deck) == 61 + 3 - 2


def test_empty_deck_and_discard():
    # Tylko teoretyczne: gracz dobiera tyle, ile jest.
    game = make_game([body(), body()], [[vir(R)], [organ_card(R)] * 3])
    game.deck = []
    game.discard = []
    game.play(Move(DISCARD, (vir(R),)))
    assert game.hands[0] == [vir(R)]  # wróciła jedyna karta ze stosu


# --- Co widać, a czego nie ---


def test_hidden_discard_known_only_to_owner():
    game = make_game([body(), body()], [[vir(R), vir(G), vir(B)], [organ_card(R)] * 3])
    game.play(Move(DISCARD, (vir(R),)))
    assert game.view(0).known_discards[vir(R)] == 1
    assert sum(game.view(1).known_discards) == 0
    assert game.view(1).discard_size == 1


def test_visible_discards_known_to_all():
    game = make_game([body(), body(R=(vir(R),))], [[vir(R)], [organ_card(R)] * 3])
    game.play(Move(PLAY_VIRUS, (vir(R),), ((1, R),)))
    for player in (0, 1):
        known = game.view(player).known_discards
        assert known[vir(R)] == 2
        assert known[organ_card(R)] == 1


def test_glove_discards_known_only_to_owner():
    game = make_game([body(), body()], [[GLOVE], [vir(R), vir(G), vir(B)]])
    game.play(Move(PLAY_GLOVE, (GLOVE,)))
    assert sum(game.view(0).known_discards) == 1  # tylko sama Rękawica
    assert sum(game.view(1).known_discards) == 4


def test_reshuffle_clears_knowledge():
    game = make_game([body(), body()], [[vir(R), vir(G), vir(B)], [organ_card(R)] * 3])
    game.play(Move(DISCARD, (vir(R),)))
    game.discard += game.deck
    game.deck = []
    game.play(Move(DISCARD, (organ_card(R),)))
    assert sum(game.view(0).known_discards) == 0
    assert sum(game.view(1).known_discards) == 0
    check_invariants(game)


def test_unknown_counts_match_hidden_cards():
    game, _ = play_random_game(3, seed=3, max_turns=40)
    for player in range(3):
        view = game.view(player)
        hidden = view.deck_size + view.discard_size - sum(view.known_discards)
        hidden += sum(view.hand_sizes) - len(view.hand)
        assert sum(view.unknown_counts()) == hidden
        assert min(view.unknown_counts()) >= 0


# --- Kopie i symulacje ---


def test_copy_is_independent():
    game = make_game([body(R=()), body()], [[vir(R)], [vac(Y)] * 3])
    clone = game.copy()
    clone.play(Move(PLAY_VIRUS, (vir(R),), ((0, R),)))
    assert game.bodies[0][R] == ()
    assert game.hands[0] == [vir(R)]
    assert game.current == 0
    assert sum(game.known_discards[0]) == 0
    check_invariants(game)


def test_sample_game_agrees_with_view():
    rng = random.Random(7)
    for seed in range(20):
        game, _ = play_random_game(2 + seed % 3, seed, max_turns=30)
        if game.winner is not None:
            continue
        view = game.view(game.current)
        sampled = sample_game(view, rng)
        check_invariants(sampled)
        assert sampled.bodies == game.bodies
        assert sampled.hands[game.current] == game.hands[game.current]
        assert [len(h) for h in sampled.hands] == [len(h) for h in game.hands]
        assert len(sampled.deck) == len(game.deck)
        assert sampled.legal_moves() == game.legal_moves()


def test_sample_game_does_not_peek():
    game = make_game([body(), body()], [[vir(R), vir(G), vir(B)], [vac(G)] * 3])
    hands = {tuple(sample_game(game.view(0), random.Random(s)).hands[1]) for s in range(50)}
    assert len(hands) > 30
