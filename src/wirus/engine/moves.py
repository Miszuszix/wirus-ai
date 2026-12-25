"""Opis ruchu i lista wszystkich legalnych ruchów.

To jest JEDYNE miejsce, które decyduje, co wolno zagrać. Boty, maska dla PPO
i terminal korzystają z tej samej listy.

Ruch składa się z trzech części:

    kind     rodzaj ruchu (stałe poniżej)
    cards    karty schodzące z ręki (przy odrzucaniu 1-3, poza tym jedna)
    targets  cele, zależnie od rodzaju ruchu:

    DISCARD        ()
    DRAW           ()                         tylko przy pustej ręce (po Rękawicy)
    PLAY_ORGAN     ((gracz, kolor),)
    PLAY_VIRUS     ((gracz, kolor organu),)
    PLAY_VACCINE   ((gracz, kolor organu),)
    PLAY_TRANSPLANT ((gracz1, kolor1), (gracz2, kolor2))   zawsze gracz1 < gracz2
    PLAY_THIEF     ((okradany, kolor organu),)
    PLAY_EPIDEMIC  ((kolor mojego organu, gracz, kolor jego organu), ...)
    PLAY_GLOVE     ()
    PLAY_ERROR     ((gracz, None),)
"""

from typing import NamedTuple

from wirus.engine.body import (
    IMMUNE, INFECTED, STERILE, can_place_vaccine, can_place_virus, fits, organ_state,
)  # fmt: skip
from wirus.engine.cards import (
    EPIDEMIC, GLOVE, MEDICAL_ERROR, NUM_COLORS, ORGAN, THIEF, TRANSPLANT, VACCINE,
    VIRUS, color_of, kind_of,
)  # fmt: skip

DISCARD = "discard"
DRAW = "draw"
PLAY_ORGAN = "organ"
PLAY_VIRUS = "virus"
PLAY_VACCINE = "vaccine"
PLAY_TRANSPLANT = "transplant"
PLAY_THIEF = "thief"
PLAY_EPIDEMIC = "epidemic"
PLAY_GLOVE = "glove"
PLAY_ERROR = "medical_error"


class Move(NamedTuple):
    kind: str
    cards: tuple
    targets: tuple = ()


def legal_moves(bodies, hand, hand_sizes, player, organ_on_opponent=False):
    """Wszystkie legalne ruchy gracza.

    Funkcja dostaje tylko to, co gracz widzi: ciała wszystkich, swoją rękę
    i liczbę kart na rękach innych. Terapii bez żadnego efektu nie ma na
    liście, bo zagranie jej to to samo co odrzucenie.
    """
    if not hand:
        # Po Rękawicy lateksowej gracz tylko dobiera karty.
        return [Move(DRAW, ())]

    moves = []
    # Dwie takie same karty na ręce dają te same ruchy, stąd set().
    for card in sorted(set(hand)):
        kind = kind_of(card)
        if kind == ORGAN:
            moves += _organ_moves(bodies, card, player, organ_on_opponent)
        elif kind == VIRUS:
            moves += _placing_moves(bodies, card, PLAY_VIRUS, can_place_virus)
        elif kind == VACCINE:
            moves += _placing_moves(bodies, card, PLAY_VACCINE, can_place_vaccine)
        elif card == TRANSPLANT:
            moves += _transplant_moves(bodies)
        elif card == THIEF:
            moves += _thief_moves(bodies, player)
        elif card == EPIDEMIC:
            moves += _epidemic_moves(bodies, player)
        elif card == GLOVE:
            moves += _glove_moves(hand_sizes, player)
        elif card == MEDICAL_ERROR:
            moves += _error_moves(bodies, player)
    return moves + _discard_moves(hand)


def _discard_moves(hand):
    """Odrzucenie 1, 2 albo 3 kart: każdy różny zestaw kart z ręki."""
    cards = sorted(hand)
    subsets = set()
    # Liczby od 1 do 2^n - 1 zapisane dwójkowo to wszystkie niepuste podzbiory.
    for mask in range(1, 2 ** len(cards)):
        subset = tuple(cards[i] for i in range(len(cards)) if mask & (1 << i))
        subsets.add(subset)
    return [Move(DISCARD, subset) for subset in sorted(subsets)]


def _organ_moves(bodies, card, player, organ_on_opponent):
    color = color_of(card)
    moves = []
    for target in range(len(bodies)):
        if target != player and not organ_on_opponent:
            continue
        if bodies[target][color] is None:
            moves.append(Move(PLAY_ORGAN, (card,), ((target, color),)))
    return moves


def _placing_moves(bodies, card, move_kind, is_allowed):
    """Wirus albo szczepionka na dowolny pasujący organ, swój lub cudzy."""
    moves = []
    for target, body in enumerate(bodies):
        for color in range(NUM_COLORS):
            lying = body[color]
            if lying is not None and is_allowed(card, color, lying):
                moves.append(Move(move_kind, (card,), ((target, color),)))
    return moves


def _transplant_moves(bodies):
    """Zamiana dwóch organów między dowolnymi dwoma graczami."""
    moves = []
    for first in range(len(bodies)):
        for second in range(first + 1, len(bodies)):
            for color1 in range(NUM_COLORS):
                for color2 in range(NUM_COLORS):
                    if _can_swap(bodies[first], color1, bodies[second], color2):
                        targets = ((first, color1), (second, color2))
                        moves.append(Move(PLAY_TRANSPLANT, (TRANSPLANT,), targets))
    return moves


def _can_swap(body1, color1, body2, color2):
    lying1 = body1[color1]
    lying2 = body2[color2]
    if lying1 is None or lying2 is None:
        return False
    if organ_state(lying1) == IMMUNE or organ_state(lying2) == IMMUNE:
        return False
    if color1 == color2:
        # Ten sam kolor: ma sens tylko, gdy leżą na nich różne karty.
        return lying1 != lying2
    # Po zamianie nikt nie może mieć dwóch takich samych organów.
    return body1[color2] is None and body2[color1] is None


def _thief_moves(bodies, player):
    moves = []
    for target, body in enumerate(bodies):
        if target == player:
            continue
        for color in range(NUM_COLORS):
            lying = body[color]
            if lying is None or organ_state(lying) == IMMUNE:
                continue
            if bodies[player][color] is None:
                moves.append(Move(PLAY_THIEF, (THIEF,), ((target, color),)))
    return moves


def _epidemic_moves(bodies, player):
    """Rozłożenia wirusów, które przenoszą ich największą możliwą liczbę."""
    # Moje wirusy: (kolor mojego organu, karta wirusa)
    sources = []
    for color in range(NUM_COLORS):
        lying = bodies[player][color]
        if lying is not None and organ_state(lying) == INFECTED:
            sources.append((color, lying[0]))

    # Cele: tylko sterylne organy innych graczy
    goals = []
    for target, body in enumerate(bodies):
        if target == player:
            continue
        for color in range(NUM_COLORS):
            if body[color] is not None and organ_state(body[color]) == STERILE:
                goals.append((target, color))

    best = []  # rozłożenia o największej dotąd liczbie wirusów
    best_size = 1  # 0 przeniesionych wirusów to brak efektu, tego nie chcemy

    def assign(index, chosen, used):
        """Wybiera cel dla wirusa numer index, potem dla następnych."""
        nonlocal best, best_size
        if len(chosen) + len(sources) - index < best_size:
            return  # nawet przeniesienie całej reszty nie da maksimum
        if index == len(sources):
            if len(chosen) > best_size:
                best = []
                best_size = len(chosen)
            best.append(tuple(chosen))
            return
        own_color, virus = sources[index]
        for goal in goals:
            if goal not in used and fits(virus, goal[1]):
                step = (own_color, goal[0], goal[1])
                assign(index + 1, chosen + [step], used | {goal})
        assign(index + 1, chosen, used)  # ten wirus zostaje u mnie

    assign(0, [], frozenset())

    # Dwa takie same wirusy (np. czerwony na czerwonym i na wielokolorowym)
    # zamienione celami dają identyczny stół. Zostawiamy jedno takie rozłożenie.
    virus_on = dict(sources)
    moves = []
    seen = set()
    for assignment in best:
        freed = tuple(step[0] for step in assignment)
        landed = tuple(sorted((step[1], step[2], virus_on[step[0]]) for step in assignment))
        if (freed, landed) not in seen:
            seen.add((freed, landed))
            moves.append(Move(PLAY_EPIDEMIC, (EPIDEMIC,), assignment))
    return moves


def _glove_moves(hand_sizes, player):
    for other, size in enumerate(hand_sizes):
        if other != player and size > 0:
            return [Move(PLAY_GLOVE, (GLOVE,))]
    return []


def _error_moves(bodies, player):
    moves = []
    for target, body in enumerate(bodies):
        # Zamiana identycznych ciał (np. dwóch pustych) nic nie zmienia.
        if target != player and body != bodies[player]:
            moves.append(Move(PLAY_ERROR, (MEDICAL_ERROR,), ((target, None),)))
    return moves
