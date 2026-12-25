"""Ustawianie kolorów w stałej kolejności, żeby sieć uczyła się szybciej.

Czerwony, zielony, niebieski i żółty mają te same zasady i tyle samo kart.
Sytuacja "mam zdrowe serce" jest więc tak samo dobra jak "mam zdrowy mózg",
ale dla sieci to dwa różne wejścia. Dlatego przed pokazaniem jej stołu
zamieniamy nazwy kolorów tak, żeby podobne sytuacje wyglądały jednakowo.

To nie jest podpowiedź strategii: niczego nie oceniamy, tylko porządkujemy.
"""

from wirus.engine.cards import NUM_CARD_TYPES, TRANSPLANT, WILD, organ_card, vaccine_card, virus_card
from wirus.engine.game import PlayerView
from wirus.engine.moves import PLAY_EPIDEMIC, Move


def color_order(view, unknown):
    """Nowa nazwa każdego koloru: wynik[stary kolor] = nowy kolor.

    Kolory sortujemy według wszystkiego, co widzi o nich sieć. Jeśli dwa kolory
    mają identyczny opis, to naprawdę nie ma między nimi żadnej różnicy.
    unknown to wynik view.unknown_counts().
    """
    n = view.num_players
    descriptions = []
    for color in range(WILD):
        description = []
        for relative in range(n):
            body = view.bodies[(view.player + relative) % n]
            lying = body[color]
            # Karty na organie: liczby zależne od rodzaju, ale nie od koloru
            description.append(-1 if lying is None else len(lying))
            if lying:
                kind, lying_color = divmod(lying[0], 5)
                description.append(kind * 2 + (lying_color == WILD))
            else:
                description.append(-1)
            # Czy karta tego koloru leży na organie wielokolorowym
            on_wild = body[WILD] or ()
            description.append(sum(1 for card in on_wild if card % 5 == color))
        for card in (organ_card(color), virus_card(color), vaccine_card(color)):
            description.append(view.hand.count(card))
            description.append(unknown[card])
        descriptions.append((description, color))
    descriptions.sort(key=lambda item: item[0], reverse=True)

    order = [WILD] * 5  # wielokolorowy zostaje sobą
    for new_color, (_, old_color) in enumerate(descriptions):
        order[old_color] = new_color
    return order


def recolor_card(card, order):
    if card >= TRANSPLANT:
        return card  # terapie nie mają koloru
    kind, color = divmod(card, 5)
    return kind * 5 + order[color]


def recolor_view(view, order, unknown):
    """Ten sam widok ze zmienionymi nazwami kolorów."""
    bodies = []
    for body in view.bodies:
        new_body = [None] * 5
        for color, lying in enumerate(body):
            if lying is not None:
                new_body[order[color]] = tuple(sorted(recolor_card(c, order) for c in lying))
        bodies.append(new_body)
    renamed = PlayerView(
        player=view.player,
        bodies=bodies,
        hand=sorted(recolor_card(card, order) for card in view.hand),
        hand_sizes=view.hand_sizes,
        deck_size=view.deck_size,
        discard_size=view.discard_size,
        known_discards=_recolor_counts(view.known_discards, order),
        public_discards=_recolor_counts(view.public_discards, order),
        organ_on_opponent=view.organ_on_opponent,
    )
    renamed.ready_unknown_counts = _recolor_counts(unknown, order)
    return renamed


def _recolor_counts(counts, order):
    result = [0] * NUM_CARD_TYPES
    for card, count in enumerate(counts):
        result[recolor_card(card, order)] = count
    return result


def recolor_move(move, order):
    """Ten sam ruch ze zmienionymi nazwami kolorów."""
    cards = tuple(recolor_card(card, order) for card in move.cards)
    if move.kind == PLAY_EPIDEMIC:
        targets = tuple((order[own], player, order[color]) for own, player, color in move.targets)
    else:
        targets = tuple(
            (player, None if color is None else order[color]) for player, color in move.targets
        )
    return Move(move.kind, cards, targets)
