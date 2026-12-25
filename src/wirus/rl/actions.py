"""Zamiana legalnych ruchów na numery akcji dla sieci.

Sieć ma stałą liczbę wyjść, po jednym na akcję. Większość ruchów to jedna
akcja. Dwa ruchy mają za dużo wariantów i są wybierane w kilku krokach:

    Przeszczep: najpierw pierwszy organ, potem drugi.
    Epidemia:   najpierw karta, potem po kolei cel dla każdego mojego wirusa.

Zasad gry tu nie ma. Każdy legalny ruch z silnika dostaje swoją "ścieżkę",
czyli ciąg akcji. Maska to po prostu te akcje, od których zaczyna się (albo
którymi ciągnie się dalej) ścieżka któregoś legalnego ruchu.

Gracze są liczeni od patrzącego: 0 = ja, 1 = następny po mnie i tak dalej.
Miejsca są zarezerwowane na 6 graczy, także przy grze 1 na 1.
"""

from wirus.engine.body import INFECTED, organ_state
from wirus.engine.cards import NUM_COLORS, color_of
from wirus.engine.game import MAX_PLAYERS
from wirus.engine.moves import (
    DISCARD, DRAW, PLAY_EPIDEMIC, PLAY_ERROR, PLAY_GLOVE, PLAY_ORGAN, PLAY_THIEF,
    PLAY_TRANSPLANT, PLAY_VACCINE, PLAY_VIRUS,
)  # fmt: skip
from wirus.rl.symmetry import color_order, recolor_move, recolor_view

# Miejsce na stole: gracz (6) razy kolor organu (5)
NUM_SLOTS = MAX_PLAYERS * NUM_COLORS

# Początki kolejnych grup akcji
A_DISCARD = 0  # 7 akcji: które z 3 kart na ręce odrzucić (maska bitowa - 1)
A_DRAW = A_DISCARD + 7
A_ORGAN = A_DRAW + 1  # u kogo i jaki kolor (cudze miejsca zwykle zablokowane)
A_VIRUS = A_ORGAN + NUM_SLOTS  # 5 kolorów wirusa razy miejsce
A_VACCINE = A_VIRUS + NUM_COLORS * NUM_SLOTS
A_THIEF = A_VACCINE + NUM_COLORS * NUM_SLOTS
A_ERROR = A_THIEF + NUM_SLOTS  # z kim zamiana ciał
A_GLOVE = A_ERROR + MAX_PLAYERS
A_TRANSPLANT = A_GLOVE + 1  # pierwszy organ do zamiany
A_EPIDEMIC = A_TRANSPLANT + NUM_SLOTS
A_TARGET = A_EPIDEMIC + 1  # następne kroki: wskazanie miejsca
A_STAY = A_TARGET + NUM_SLOTS  # Epidemia: ten wirus zostaje u mnie
NUM_ACTIONS = A_STAY + 1


def slot(target, color, player, num_players):
    """Numer miejsca na stole widziany oczami gracza player."""
    return ((target - player) % num_players) * NUM_COLORS + color


def discard_action(hand, cards):
    """Akcja odrzucenia: które miejsca na (posortowanej) ręce schodzą."""
    left = list(cards)
    mask = 0
    for position, card in enumerate(hand):
        if card in left:
            left.remove(card)
            mask |= 1 << position
    return A_DISCARD + mask - 1


def move_path(move, view):
    """Ciąg akcji, który oznacza dany ruch."""
    player = view.player
    n = view.num_players
    kind = move.kind
    if kind == DISCARD:
        return (discard_action(view.hand, move.cards),)
    if kind == DRAW:
        return (A_DRAW,)
    if kind == PLAY_GLOVE:
        return (A_GLOVE,)
    if kind == PLAY_ERROR:
        return (A_ERROR + (move.targets[0][0] - player) % n,)
    if kind == PLAY_EPIDEMIC:
        return _epidemic_path(move, view)
    if kind == PLAY_TRANSPLANT:
        # Zamiana A z B to to samo co B z A, więc ustalamy jedną kolejność.
        slots = sorted(slot(target, color, player, n) for target, color in move.targets)
        return (A_TRANSPLANT + slots[0], A_TARGET + slots[1])

    place = slot(move.targets[0][0], move.targets[0][1], player, n)
    if kind == PLAY_ORGAN:
        return (A_ORGAN + place,)
    if kind == PLAY_THIEF:
        return (A_THIEF + place,)
    if kind == PLAY_VIRUS:
        return (A_VIRUS + color_of(move.cards[0]) * NUM_SLOTS + place,)
    if kind == PLAY_VACCINE:
        return (A_VACCINE + color_of(move.cards[0]) * NUM_SLOTS + place,)
    raise ValueError(f"Nieznany ruch: {move}")


def infected_colors(body):
    """Kolory moich zarażonych organów, w stałej kolejności."""
    return [
        color
        for color, lying in enumerate(body)
        if lying is not None and organ_state(lying) == INFECTED
    ]


def _epidemic_path(move, view):
    goals = {own: (target, color) for own, target, color in move.targets}
    path = [A_EPIDEMIC]
    for own in infected_colors(view.bodies[view.player]):
        if own in goals:
            target, color = goals[own]
            path.append(A_TARGET + slot(target, color, view.player, view.num_players))
        else:
            path.append(A_STAY)
    return tuple(path)


class Decision:
    """Jeden wybór ruchu, być może złożony z kilku akcji.

    options() to legalne akcje w tym kroku. choose(akcja) zawęża listę ruchów.
    Gdy zostaje jeden ruch, move przestaje być None i decyzja jest gotowa.

    sort_colors=True pokazuje sieci kolory w stałej kolejności (symmetry.py).
    Wynik w move ma zawsze prawdziwe kolory.
    """

    def __init__(self, view, moves=None, sort_colors=False):
        moves = view.legal_moves() if moves is None else moves
        if sort_colors:
            unknown = view.unknown_counts()
            order = color_order(view, unknown)
            view = recolor_view(view, order, unknown)
            self.candidates = [(move_path(recolor_move(move, order), view), move) for move in moves]
        else:
            self.candidates = [(move_path(move, view), move) for move in moves]
        self.view = view  # to widzi sieć
        self.chosen = ()  # wybrane dotąd akcje
        self.move = moves[0] if len(moves) == 1 else None

    def options(self):
        step = len(self.chosen)
        return sorted({path[step] for path, _ in self.candidates})

    def choose(self, action):
        step = len(self.chosen)
        self.candidates = [c for c in self.candidates if c[0][step] == action]
        if not self.candidates:
            raise ValueError(f"Akcja {action} jest niedozwolona")
        self.chosen += (int(action),)
        if len(self.candidates) == 1:
            self.move = self.candidates[0][1]
