"""Trudne przypadki z docs/silnik-przypadki.md: organy, wirusy, terapie."""

import pytest
from helpers import (
    B, G, R, W, Y, body, check_invariants, make_game, moves_of, organ_card, play_only,
    targets_of, vac, vir,
)  # fmt: skip

from wirus.engine.cards import EPIDEMIC, GLOVE, MEDICAL_ERROR, THIEF, TRANSPLANT
from wirus.engine.moves import (
    DISCARD, DRAW, PLAY_EPIDEMIC, PLAY_ERROR, PLAY_GLOVE, PLAY_ORGAN, PLAY_THIEF,
    PLAY_TRANSPLANT, PLAY_VACCINE, PLAY_VIRUS, Move,
)  # fmt: skip

FILL = [organ_card(R), organ_card(R), organ_card(R)]  # obojętna ręka przeciwnika


# --- Organy ---


def test_duplicate_organ_not_allowed():
    game = make_game([body(R=()), body()], [[organ_card(R), organ_card(G)], FILL])
    assert targets_of(game, PLAY_ORGAN) == {((0, G),)}


def test_wild_organ_next_to_four_normal():
    mine = body(R=(vir(R),), G=(vir(G),), B=(), Y=())
    game = make_game([mine, body()], [[organ_card(W)], FILL])
    play_only(game, PLAY_ORGAN)
    assert game.bodies[0][W] == ()
    assert game.winner is None  # tylko 3 zdrowe


def test_organ_on_opponent_only_with_switch():
    hands = [[organ_card(G)], FILL]
    game = make_game([body(), body()], hands)
    assert targets_of(game, PLAY_ORGAN) == {((0, G),)}
    game = make_game([body(), body()], hands, organ_on_opponent=True)
    assert targets_of(game, PLAY_ORGAN) == {((0, G),), ((1, G),)}


# --- Wirusy i szczepionki ---


@pytest.mark.parametrize(
    "lying, card, after, discarded",
    [
        ((), vir(R), (vir(R),), []),
        ((), vir(W), (vir(W),), []),
        ((vir(R),), vir(R), None, [organ_card(R), vir(R), vir(R)]),
        ((vir(R),), vir(W), None, [organ_card(R), vir(R), vir(W)]),
        ((vir(W),), vir(R), None, [organ_card(R), vir(R), vir(W)]),
        ((vac(R),), vir(R), (), [vac(R), vir(R)]),
        ((vac(R),), vir(W), (), [vac(R), vir(W)]),
        ((vac(W),), vir(B), (), [vac(W), vir(B)]),
    ],
)
def test_virus_effects(lying, card, after, discarded):
    game = make_game([body(), body(R=lying)], [[card], FILL])
    play_only(game, PLAY_VIRUS)
    assert game.bodies[1][R] == after
    assert sorted(game.discard) == sorted(discarded)


@pytest.mark.parametrize(
    "lying, card, after, discarded",
    [
        ((), vac(R), (vac(R),), []),
        ((), vac(W), (vac(W),), []),
        ((vir(R),), vac(R), (), [vir(R), vac(R)]),
        ((vir(R),), vac(W), (), [vir(R), vac(W)]),
        ((vir(W),), vac(B), (), [vir(W), vac(B)]),
        ((vac(R),), vac(R), (vac(R), vac(R)), []),
        ((vac(W),), vac(R), (vac(R), vac(W)), []),
    ],
)
def test_vaccine_effects(lying, card, after, discarded):
    game = make_game([body(R=lying), body()], [[card], FILL])
    play_only(game, PLAY_VACCINE)
    assert game.bodies[0][R] == after
    assert sorted(game.discard) == sorted(discarded)


@pytest.mark.parametrize(
    "lying, card",
    [((vir(R),), vir(B)), ((vir(W),), vir(B)), ((vac(R),), vir(B)), ((), vir(B))],
)
def test_wrong_color_virus(lying, card):
    game = make_game([body(), body(R=lying)], [[card], FILL])
    assert moves_of(game, PLAY_VIRUS) == []


@pytest.mark.parametrize(
    "lying, card",
    [((vac(R),), vac(B)), ((vac(W),), vac(B)), ((vir(R),), vac(B)), ((), vac(B))],
)
def test_wrong_color_vaccine(lying, card):
    game = make_game([body(R=lying), body()], [[card], FILL])
    assert moves_of(game, PLAY_VACCINE) == []


@pytest.mark.parametrize("first, second", [(vac(B), vac(B)), (vac(B), vac(G)), (vac(W), vac(W))])
def test_wild_organ_immunized_by_any_two(first, second):
    game = make_game([body(W=(first,)), body()], [[second], FILL])
    play_only(game, PLAY_VACCINE)
    assert game.bodies[0][W] == tuple(sorted((first, second)))


def test_card_does_not_change_wild_organ_color():
    # Na wielokolorowym leży niebieski wirus, a niszczy go czerwony.
    game = make_game([body(), body(W=(vir(B),))], [[vir(R)], FILL])
    play_only(game, PLAY_VIRUS)
    assert game.bodies[1][W] is None


def test_immune_organ_is_untouchable():
    hand = [vir(R), vir(W), vac(R)]
    game = make_game([body(G=()), body(R=(vac(R), vac(W)))], [hand, FILL])
    for kind in (PLAY_VIRUS, PLAY_VACCINE):
        assert ((1, R),) not in targets_of(game, kind)
    game = make_game([body(G=()), body(R=(vac(R), vac(W)))], [[THIEF, TRANSPLANT], FILL])
    assert moves_of(game, PLAY_THIEF) == []
    assert moves_of(game, PLAY_TRANSPLANT) == []


def test_virus_and_vaccine_on_own_and_other_organ():
    game = make_game([body(R=()), body(R=())], [[vir(R), vac(R)], FILL])
    both = {((0, R),), ((1, R),)}
    assert targets_of(game, PLAY_VIRUS) == both
    assert targets_of(game, PLAY_VACCINE) == both


# --- Przeszczep ---


def test_transplant_between_two_other_players_with_cards():
    bodies = [body(), body(R=(vir(R),)), body(G=(vac(G),))]
    game = make_game(bodies, [[TRANSPLANT], [], []])
    play_only(game, PLAY_TRANSPLANT)
    assert game.bodies[1] == body(G=(vac(G),))
    assert game.bodies[2] == body(R=(vir(R),))
    assert game.discard == [TRANSPLANT]


def test_transplant_cannot_make_duplicates():
    # Oddanie czerwonego za zielony dałoby graczowi 0 dwa zielone.
    game = make_game([body(R=(), G=()), body(G=())], [[TRANSPLANT], FILL])
    assert moves_of(game, PLAY_TRANSPLANT) == []
    # A tu gracz 1 miałby dwa czerwone.
    game = make_game([body(R=()), body(R=(), G=())], [[TRANSPLANT], FILL])
    assert moves_of(game, PLAY_TRANSPLANT) == []


def test_transplant_same_color_when_state_differs():
    game = make_game([body(R=(vir(R),)), body(R=())], [[TRANSPLANT], FILL])
    play_only(game, PLAY_TRANSPLANT)
    assert game.bodies == [body(R=()), body(R=(vir(R),))]


def test_transplant_can_make_other_player_win():
    bodies = [
        body(R=()),
        body(R=(), G=(), B=(), Y=(vir(Y),)),
        body(Y=()),
    ]
    game = make_game(bodies, [[TRANSPLANT], [], []])
    game.play(Move(PLAY_TRANSPLANT, (TRANSPLANT,), ((1, Y), (2, Y))))
    assert game.winner == 1
    check_invariants(game)
    assert game.hands[0] == []  # koniec natychmiast, bez dobierania
    assert game.legal_moves() == []
    with pytest.raises(ValueError):
        game.play(Move(DRAW, ()))


# --- Złodziej organów ---


@pytest.mark.parametrize("lying", [(), (vir(G),), (vac(G),)])
def test_thief_takes_organ_with_cards(lying):
    game = make_game([body(R=()), body(R=(), G=lying)], [[THIEF], FILL])
    play_only(game, PLAY_THIEF)  # czerwony już mam, więc cel jest jeden
    assert game.bodies[0] == body(R=(), G=lying)
    assert game.bodies[1] == body(R=())


# --- Epidemia ---


def epidemic_targets(game):
    return {frozenset(move.targets) for move in moves_of(game, PLAY_EPIDEMIC)}


def test_epidemic_example_from_rules():
    # Wirus żółty i wielokolorowy, przeciwnik ma sterylny żółty i czerwony.
    mine = body(Y=(vir(Y),), G=(vir(W),))
    game = make_game([mine, body(Y=(), R=())], [[EPIDEMIC], FILL])
    play_only(game, PLAY_EPIDEMIC)
    assert game.bodies[0] == body(Y=(), G=())
    assert game.bodies[1] == body(Y=(vir(Y),), R=(vir(W),))


def test_epidemic_target_must_be_sterile():
    mine = body(R=(vir(R),))
    for lying in [(vir(W),), (vac(R),), (vac(R), vac(R))]:
        game = make_game([list(mine), body(R=lying)], [[EPIDEMIC], FILL])
        assert moves_of(game, PLAY_EPIDEMIC) == []


def test_epidemic_virus_without_target_stays():
    mine = body(R=(vir(R),), G=(vir(G),))
    game = make_game([mine, body(R=())], [[EPIDEMIC], FILL])
    play_only(game, PLAY_EPIDEMIC)
    assert game.bodies[0] == body(R=(), G=(vir(G),))
    assert game.bodies[1] == body(R=(vir(R),))


def test_epidemic_one_virus_per_organ():
    # Dwa wirusy, jeden cel: przenosi się dokładnie jeden, do wyboru który.
    mine = body(R=(vir(R),), G=(vir(W),))
    game = make_game([mine, body(R=())], [[EPIDEMIC], FILL])
    assert epidemic_targets(game) == {frozenset({(R, 1, R)}), frozenset({(G, 1, R)})}


def test_epidemic_choice_of_player():
    game = make_game([body(R=(vir(R),)), body(R=()), body(R=())], [[EPIDEMIC], [], []])
    assert epidemic_targets(game) == {frozenset({(R, 1, R)}), frozenset({(R, 2, R)})}


def test_epidemic_two_same_viruses():
    # Czerwone wirusy na czerwonym i na wielokolorowym organie, cele u dwóch
    # graczy. Zamiana celów daje identyczny stół, więc na liście jest jeden ruch.
    mine = body(R=(vir(R),), W=(vir(R),))
    game = make_game([mine, body(R=()), body(R=())], [[EPIDEMIC], [], []])
    play_only(game, PLAY_EPIDEMIC)
    assert game.bodies == [body(R=(), W=()), body(R=(vir(R),)), body(R=(vir(R),))]


def test_epidemic_always_moves_maximum():
    # Czerwony mógłby pójść na wielokolorowy, ale wtedy zielony by został.
    mine = body(R=(vir(R),), G=(vir(G),))
    game = make_game([mine, body(R=(), W=())], [[EPIDEMIC], FILL])
    assert epidemic_targets(game) == {frozenset({(R, 1, R), (G, 1, W)})}


def test_epidemic_never_targets_own_organs():
    # Mój sterylny czerwony nie jest celem, choć wirus by na niego pasował.
    mine = body(R=(), G=(vir(W),))
    game = make_game([list(mine), body(B=())], [[EPIDEMIC], FILL])
    assert epidemic_targets(game) == {frozenset({(G, 1, B)})}
    game = make_game([list(mine), body()], [[EPIDEMIC], FILL])
    assert moves_of(game, PLAY_EPIDEMIC) == []


def test_epidemic_can_win():
    mine = body(R=(vir(R),), G=(), B=(), Y=())
    game = make_game([mine, body(R=())], [[EPIDEMIC], FILL])
    play_only(game, PLAY_EPIDEMIC)
    assert game.winner == 0


# --- Rękawica lateksowa ---


def test_glove_makes_others_only_draw():
    hands = [[GLOVE, vir(R), vir(G)], FILL, [vir(B), vir(B), vir(B)]]
    game = make_game([body(), body(), body()], hands)
    play_only(game, PLAY_GLOVE)
    assert len(game.hands[0]) == 3
    assert game.hands[1] == game.hands[2] == []
    for player in (1, 2):
        assert game.current == player
        assert game.legal_moves() == [Move(DRAW, ())]
        play_only(game, DRAW)
        assert len(game.hands[player]) == 3
    assert game.current == 0
    assert moves_of(game, DRAW) == []


def test_glove_needs_any_other_player_with_cards():
    # Następny gracz ma pustą rękę, ale kolejny ma karty.
    game = make_game([body(), body(), body()], [[GLOVE], [], [vir(B)]])
    assert len(moves_of(game, PLAY_GLOVE)) == 1


# --- Błąd lekarski ---


def test_medical_error_swaps_whole_bodies():
    mine = body(R=(vac(R), vac(R)), G=(vir(G),))
    game = make_game([mine, body()], [[MEDICAL_ERROR], FILL])
    play_only(game, PLAY_ERROR)
    assert game.bodies == [body(), body(R=(vac(R), vac(R)), G=(vir(G),))]


def test_medical_error_cannot_be_used_on_equal_bodies():
    game = make_game([body(), body()], [[MEDICAL_ERROR], FILL])
    assert moves_of(game, PLAY_ERROR) == []


# Sam Błąd lekarski nie może nikomu dać wygranej: przed ruchem nikt nie ma
# 4 zdrowych organów, a ciała tylko zmieniają właściciela.
def test_medical_error_never_wins():
    bodies = [body(R=(), G=(), B=()), body(R=(), G=(), Y=(), W=(vir(R),))]
    game = make_game(bodies, [[MEDICAL_ERROR], FILL])
    play_only(game, PLAY_ERROR)
    assert game.winner is None


# --- Odrzucanie i terapie bez efektu ---


def test_discard_subsets():
    game = make_game([body(), body()], [[vir(R), vir(G), vir(B)], FILL])
    moves = game.legal_moves()
    assert {move.kind for move in moves} == {DISCARD}  # nie ma pasowania
    assert sorted(len(move.cards) for move in moves) == [1, 1, 1, 2, 2, 2, 3]


def test_discard_subsets_with_equal_cards():
    game = make_game([body(), body()], [[vir(R), vir(R), vir(B)], FILL])
    assert len(game.legal_moves()) == 5  # R, B, RR, RB, RRB


def test_therapies_without_effect_are_not_moves():
    game = make_game([body(), body()], [[EPIDEMIC, THIEF, TRANSPLANT], FILL])
    assert {move.kind for move in game.legal_moves()} == {DISCARD}
    game = make_game([body(), body()], [[MEDICAL_ERROR, GLOVE], []])
    assert {move.kind for move in game.legal_moves()} == {DISCARD}
