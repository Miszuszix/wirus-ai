"""Zamiana tego, co widzi gracz, na liczby dla sieci.

Wejście powstaje wyłącznie z PlayerView, więc cudzych kart i kolejności talii
tu nie ma. Nie ma też żadnych podpowiedzi, co jest dobre: tylko stan stołu,
własna ręka i policzone karty.

Układ (gracze liczeni od patrzącego, puste miejsca wyzerowane):
    6 x 42  gracze: 5 organów po 7 cech, kolor karty na organie wielokolorowym,
            czy gracz istnieje, liczba kart na ręce, liczba zdrowych organów
    80      ręka: ile mam każdej karty, potem która karta na którym miejscu
    20      jaka część każdej karty jest jeszcze w niewidocznych miejscach
    2       wielkość talii i stosu
    37      wybór w toku (drugi krok Przeszczepu, kolejne kroki Epidemii)
"""

import numpy as np

from wirus.engine.body import IMMUNE, INFECTED, STERILE, healthy_count, organ_state
from wirus.engine.cards import CARD_COUNTS, DECK_SIZE, NUM_CARD_TYPES, NUM_COLORS, WILD, color_of
from wirus.engine.game import HAND_SIZE, MAX_PLAYERS
from wirus.rl.actions import A_EPIDEMIC, A_STAY, A_TARGET, A_TRANSPLANT, NUM_SLOTS, infected_colors

ORGAN_FEATURES = 7
PLAYER_FEATURES = NUM_COLORS * ORGAN_FEATURES + 4 + 3
O_HAND = MAX_PLAYERS * PLAYER_FEATURES
O_HAND_SLOTS = O_HAND + NUM_CARD_TYPES
O_UNKNOWN = O_HAND_SLOTS + HAND_SIZE * NUM_CARD_TYPES
O_PILES = O_UNKNOWN + NUM_CARD_TYPES
O_PENDING = O_PILES + 2
OBSERVATION_SIZE = O_PENDING + 2 + NUM_SLOTS + NUM_COLORS


def encode(decision):
    """Wejście sieci dla podejmowanej właśnie decyzji."""
    view = decision.view
    obs = np.zeros(OBSERVATION_SIZE, dtype=np.float32)
    n = view.num_players
    for relative in range(n):
        player = (view.player + relative) % n
        _encode_player(obs, relative * PLAYER_FEATURES, view.bodies[player], view.hand_sizes[player])

    for position, card in enumerate(view.hand):
        obs[O_HAND + card] += 1.0
        obs[O_HAND_SLOTS + position * NUM_CARD_TYPES + card] = 1.0
    for card, count in enumerate(view.unknown_counts()):
        obs[O_UNKNOWN + card] = count / CARD_COUNTS[card]
    obs[O_PILES] = view.deck_size / DECK_SIZE
    obs[O_PILES + 1] = view.discard_size / DECK_SIZE

    if decision.chosen:
        _encode_pending(obs, decision)
    return obs


def _encode_player(obs, start, body, hand_size):
    for color, lying in enumerate(body):
        if lying is None:
            continue
        place = start + color * ORGAN_FEATURES
        obs[place] = 1.0  # organ istnieje
        state = organ_state(lying)
        if state == STERILE:
            obs[place + 1] = 1.0
        elif state == IMMUNE:
            obs[place + 6] = 1.0
        else:
            first = 2 if state == INFECTED else 4
            obs[place + first] = 1.0
            lying_color = color_of(lying[0])
            if lying_color == WILD:
                obs[place + first + 1] = 1.0
            elif color == WILD:
                # Na zwykłym organie kolor karty jest oczywisty, tu nie.
                obs[start + NUM_COLORS * ORGAN_FEATURES + lying_color] = 1.0
    end = start + PLAYER_FEATURES
    obs[end - 3] = 1.0  # gracz istnieje
    obs[end - 2] = hand_size / HAND_SIZE
    obs[end - 1] = healthy_count(body) / 4


def _encode_pending(obs, decision):
    """Co już wybrano w ruchu składającym się z kilku akcji."""
    first = decision.chosen[0]
    marks = O_PENDING + 2
    if A_TRANSPLANT <= first < A_EPIDEMIC:
        obs[O_PENDING] = 1.0
        obs[marks + first - A_TRANSPLANT] = 1.0
        return
    obs[O_PENDING + 1] = 1.0
    for action in decision.chosen[1:]:
        if action != A_STAY:
            obs[marks + action - A_TARGET] = 1.0
    # Który z moich wirusów szuka teraz celu
    colors = infected_colors(decision.view.bodies[decision.view.player])
    obs[marks + NUM_SLOTS + colors[len(decision.chosen) - 1]] = 1.0
