"""Pomocnicze funkcje do budowania konkretnych sytuacji w testach."""

import random

from wirus.engine.body import empty_body
from wirus.engine.cards import (
    BLUE, GREEN, RED, WILD, YELLOW, build_deck, organ_card, vaccine_card, virus_card,
)  # fmt: skip
from wirus.engine.game import Game, cards_on_table, check_invariants

R, G, B, Y, W = RED, GREEN, BLUE, YELLOW, WILD


def vir(color):
    return virus_card(color)


def vac(color):
    return vaccine_card(color)


def body(**organs):
    """body(R=(), G=(vir(G),)) to ciało z czerwonym i zielonym organem."""
    result = empty_body()
    for name, lying in organs.items():
        result["RGBYW".index(name)] = lying
    return result


def make_game(bodies, hands, current=0, organ_on_opponent=False, seed=0):
    """Partia w podanej sytuacji. Reszta kart trafia do potasowanej talii."""
    game = Game(len(bodies), random.Random(seed), organ_on_opponent)
    deck = build_deck()
    for card in cards_on_table(bodies):
        deck.remove(card)
    for hand in hands:
        for card in hand:
            deck.remove(card)
    game.rng.shuffle(deck)
    game.bodies = bodies
    game.hands = [sorted(hand) for hand in hands]
    game.deck = deck
    game.discard = []
    game.known_discards = [[0] * 20 for _ in bodies]
    game.public_discards = [0] * 20
    game.current = current
    check_invariants(game)
    return game


def moves_of(game, kind):
    """Legalne ruchy jednego rodzaju."""
    return [move for move in game.legal_moves() if move.kind == kind]


def targets_of(game, kind):
    """Zbiór celów wszystkich legalnych ruchów jednego rodzaju."""
    return {move.targets for move in moves_of(game, kind)}


def play_only(game, kind):
    """Zagrywa ruch danego rodzaju, sprawdzając, że jest dokładnie jeden."""
    moves = moves_of(game, kind)
    assert len(moves) == 1, moves
    game.play(moves[0])
    check_invariants(game)


__all__ = [
    "R", "G", "B", "Y", "W", "vir", "vac", "body", "make_game", "moves_of",
    "targets_of", "play_only", "organ_card", "check_invariants",
]  # fmt: skip
