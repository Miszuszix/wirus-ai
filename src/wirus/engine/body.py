"""Ciało gracza: organy i karty, które na nich leżą.

Ciało to lista 5 miejsc, po jednym na kolor organu:

    None                      nie ma organu tego koloru
    ()                        organ sterylny
    (wirus,)                  organ zarażony
    (szczepionka,)            organ zaszczepiony
    (szczepionka, szczepionka) organ uodporniony

Jedno miejsce na kolor oznacza, że dwóch takich samych organów po prostu
nie da się mieć. To jest dokładnie zasada z gry.
"""

from wirus.engine.cards import NUM_COLORS, VIRUS, WILD, color_of, kind_of

# Stany organu
STERILE = 0
INFECTED = 1
VACCINATED = 2
IMMUNE = 3

HEALTHY_TO_WIN = 4


def empty_body():
    return [None] * NUM_COLORS


def organ_state(lying):
    """Stan organu na podstawie leżących na nim kart (organ musi istnieć)."""
    if len(lying) == 0:
        return STERILE
    if len(lying) == 2:
        return IMMUNE
    if kind_of(lying[0]) == VIRUS:
        return INFECTED
    return VACCINATED


def healthy_count(body):
    """Liczba zdrowych organów, czyli wszystkich bez wirusa."""
    count = 0
    for lying in body:
        if lying is not None and organ_state(lying) != INFECTED:
            count += 1
    return count


def has_won(body):
    return healthy_count(body) >= HEALTHY_TO_WIN


def fits(card, organ_color):
    """Czy karta pasuje kolorem do organu (zwykła zasada kładzenia na organ)."""
    card_color = color_of(card)
    return card_color == WILD or organ_color == WILD or card_color == organ_color


def can_place_virus(card, organ_color, lying):
    """Czy wolno zagrać tego wirusa na ten organ."""
    state = organ_state(lying)
    if state == IMMUNE:
        return False
    if state == VACCINATED and color_of(lying[0]) == WILD:
        # Wielokolorową szczepionkę niszczy dowolny wirus.
        return True
    return fits(card, organ_color)


def can_place_vaccine(card, organ_color, lying):
    """Czy wolno zagrać tę szczepionkę na ten organ."""
    state = organ_state(lying)
    if state == IMMUNE:
        return False
    if state == INFECTED and color_of(lying[0]) == WILD:
        # Wielokolorowego wirusa leczy dowolna szczepionka.
        return True
    return fits(card, organ_color)
