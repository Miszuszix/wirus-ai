"""Co ruch robi z kartami na stole.

Funkcja apply_to_bodies zmienia tylko ciała. Ręce, talia i stos są w game.py.
Dzięki temu bot może sprawdzić "co by było, gdyby" na kopii ciał, nie znając
cudzych kart.
"""

from wirus.engine.body import INFECTED, STERILE, VACCINATED, organ_state
from wirus.engine.cards import color_of, organ_card
from wirus.engine.moves import (
    PLAY_EPIDEMIC, PLAY_ERROR, PLAY_ORGAN, PLAY_THIEF, PLAY_TRANSPLANT, PLAY_VACCINE,
    PLAY_VIRUS,
)  # fmt: skip


def copy_bodies(bodies):
    return [list(body) for body in bodies]


def apply_to_bodies(bodies, player, move):
    """Wykonuje legalny ruch na ciałach.

    Zwraca karty, które poszły na stos odrzuconych i które wszyscy widzieli
    (zagrane terapie, zniesione karty, zniszczone organy). Odrzucenia z ręki
    i Rękawicy tu nie ma, bo na stole nic nie zmieniają.
    """
    kind = move.kind
    if kind == PLAY_ORGAN:
        target, color = move.targets[0]
        bodies[target][color] = ()
        return []
    if kind == PLAY_VIRUS:
        target, color = move.targets[0]
        return _place_virus(bodies[target], color, move.cards[0])
    if kind == PLAY_VACCINE:
        target, color = move.targets[0]
        return _place_vaccine(bodies[target], color, move.cards[0])
    if kind == PLAY_TRANSPLANT:
        (player1, color1), (player2, color2) = move.targets
        lying1 = bodies[player1][color1]
        lying2 = bodies[player2][color2]
        # Najpierw zdejmujemy oba, potem kładziemy: działa też dla tego samego koloru.
        bodies[player1][color1] = None
        bodies[player2][color2] = None
        bodies[player1][color2] = lying2
        bodies[player2][color1] = lying1
        return [move.cards[0]]
    if kind == PLAY_THIEF:
        target, color = move.targets[0]
        bodies[player][color] = bodies[target][color]
        bodies[target][color] = None
        return [move.cards[0]]
    if kind == PLAY_EPIDEMIC:
        for own_color, target, color in move.targets:
            bodies[target][color] = bodies[player][own_color]
            bodies[player][own_color] = ()
        return [move.cards[0]]
    if kind == PLAY_ERROR:
        target = move.targets[0][0]
        bodies[player], bodies[target] = bodies[target], bodies[player]
        return [move.cards[0]]
    # DISCARD, DRAW, PLAY_GLOVE: stół się nie zmienia.
    return []


def _place_virus(body, color, card):
    lying = body[color]
    state = organ_state(lying)
    if state == STERILE:
        body[color] = (card,)
        return []
    if state == INFECTED:
        # Drugi wirus: organ zniszczony, wszystkie 3 karty na stos.
        body[color] = None
        return [organ_card(color), lying[0], card]
    if state == VACCINATED:
        # Wirus i szczepionka się znoszą, organ zostaje sterylny.
        body[color] = ()
        return [lying[0], card]
    raise ValueError(f"Organ uodporniony, nie można zagrać wirusa ({color_of(card)})")


def _place_vaccine(body, color, card):
    lying = body[color]
    state = organ_state(lying)
    if state == STERILE:
        body[color] = (card,)
        return []
    if state == INFECTED:
        body[color] = ()
        return [lying[0], card]
    if state == VACCINATED:
        # Sortujemy, żeby kolejność zagrania nie dawała "różnych" ciał.
        body[color] = tuple(sorted((lying[0], card)))
        return []
    raise ValueError(f"Organ uodporniony, nie można zagrać szczepionki ({color_of(card)})")
