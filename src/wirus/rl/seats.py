"""Przeniesienie wiedzy z gry 1 na 1 na większy stół.

Model 1 na 1 zna tylko przeciwnika na miejscu 1. Miejsca 2-5 były zawsze
puste, więc wagi sieci dla nich są przypadkowe i model atakuje tylko gracza 1.
Na początek kopiujemy więc wagi miejsca 1 na miejsca 2-5: "każdy przeciwnik
jest taki, jak ten, którego znam". Różnic między miejscami uczy już trening.

W grze 1 na 1 nic się nie zmienia, bo miejsca 2-5 są tam puste.
"""

from wirus.engine.cards import NUM_COLORS
from wirus.engine.game import MAX_PLAYERS
from wirus.rl.actions import (
    A_ERROR, A_ORGAN, A_TARGET, A_THIEF, A_TRANSPLANT, A_VACCINE, A_VIRUS, NUM_SLOTS,
)  # fmt: skip
from wirus.rl.observation import O_PENDING, PLAYER_FEATURES


def input_pairs():
    """Pary (wejście dla miejsca 1, to samo wejście dla miejsca 2-5)."""
    pairs = []
    marks = O_PENDING + 2  # zaznaczone miejsca przy wyborze w kilku krokach
    for seat in range(2, MAX_PLAYERS):
        for feature in range(PLAYER_FEATURES):
            pairs.append((PLAYER_FEATURES + feature, seat * PLAYER_FEATURES + feature))
        for color in range(NUM_COLORS):
            pairs.append((marks + NUM_COLORS + color, marks + seat * NUM_COLORS + color))
    return pairs


def action_pairs():
    """Pary (akcja na miejscu 1, ta sama akcja na miejscu 2-5)."""
    # Wirusy i szczepionki mają osobną grupę miejsc dla każdego koloru karty.
    groups = [A_ORGAN, A_THIEF, A_TRANSPLANT, A_TARGET]
    for card_color in range(NUM_COLORS):
        groups.append(A_VIRUS + card_color * NUM_SLOTS)
        groups.append(A_VACCINE + card_color * NUM_SLOTS)
    pairs = []
    for seat in range(2, MAX_PLAYERS):
        pairs.append((A_ERROR + 1, A_ERROR + seat))
        for group in groups:
            for color in range(NUM_COLORS):
                pairs.append((group + NUM_COLORS + color, group + seat * NUM_COLORS + color))
    return pairs


def copy_to_other_seats(first_layers, last_weight, last_bias):
    """Zmienia w miejscu macierze sieci (numpy albo torch).

    first_layers: macierze pierwszych warstw (neuron, wejście),
    last_weight i last_bias: ostatnia warstwa polityki (akcja, neuron).
    """
    sources, targets = map(list, zip(*input_pairs()))
    for weight in first_layers:
        weight[:, targets] = weight[:, sources]
    sources, targets = map(list, zip(*action_pairs()))
    last_weight[targets] = last_weight[sources]
    last_bias[targets] = last_bias[sources]
