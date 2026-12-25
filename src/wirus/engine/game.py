"""Partia: rozdanie, tury, dobieranie, wygrana i to, co widzi każdy gracz."""

import random

from wirus.engine.body import empty_body, has_won
from wirus.engine.cards import (
    CARD_COUNTS, DECK_SIZE, NUM_CARD_TYPES, NUM_COLORS, build_deck, organ_card,
)  # fmt: skip
from wirus.engine.effects import apply_to_bodies, copy_bodies
from wirus.engine.moves import DISCARD, PLAY_GLOVE, legal_moves

HAND_SIZE = 3
MIN_PLAYERS = 2
MAX_PLAYERS = 6


class PlayerView:
    """Wszystko, co jeden gracz wie o partii. Boty dostają tylko to.

    Ciała są te same co w partii (bez kopiowania, żeby było szybko), więc
    bot nie może ich zmieniać. Do prób służy copy_bodies.
    """

    def __init__(
        self, player, bodies, hand, hand_sizes, deck_size, discard_size,
        known_discards, public_discards, organ_on_opponent=False,
    ):  # fmt: skip
        self.player = player  # numer gracza, który patrzy
        self.bodies = bodies
        self.hand = hand
        self.hand_sizes = hand_sizes
        self.deck_size = deck_size
        self.discard_size = discard_size
        # Ile kart każdego rodzaju na pewno leży na stosie odrzuconych
        self.known_discards = known_discards
        # Ta część powyższej wiedzy, którą mają wszyscy przy stole
        self.public_discards = public_discards
        self.organ_on_opponent = organ_on_opponent
        # Gotowy wynik unknown_counts, jeśli ktoś policzył go już wcześniej
        self.ready_unknown_counts = None

    @property
    def num_players(self):
        return len(self.bodies)

    def legal_moves(self):
        return legal_moves(
            self.bodies, self.hand, self.hand_sizes, self.player, self.organ_on_opponent
        )

    def unknown_counts(self):
        """Ile kart każdego rodzaju jest w miejscach, których gracz nie widzi.

        Te miejsca to talia, ręce innych i karty odrzucone zakryte.
        """
        if self.ready_unknown_counts is not None:
            return self.ready_unknown_counts
        counts = [CARD_COUNTS[card] - self.known_discards[card] for card in range(NUM_CARD_TYPES)]
        for card in self.hand:
            counts[card] -= 1
        for card in cards_on_table(self.bodies):
            counts[card] -= 1
        return counts


def cards_on_table(bodies):
    """Lista wszystkich kart leżących w ciałach graczy."""
    cards = []
    for body in bodies:
        for color in range(NUM_COLORS):
            if body[color] is not None:
                cards.append(organ_card(color))
                cards.extend(body[color])
    return cards


class Game:
    """Jedna partia. Cała losowość pochodzi z przekazanego rng."""

    def __init__(self, num_players, rng, organ_on_opponent=False):
        if not MIN_PLAYERS <= num_players <= MAX_PLAYERS:
            raise ValueError("Graczy musi być od 2 do 6")
        self.rng = rng
        self.organ_on_opponent = organ_on_opponent
        self.bodies = [empty_body() for _ in range(num_players)]
        self.hands = [[] for _ in range(num_players)]
        self.deck = build_deck()
        self.rng.shuffle(self.deck)
        self.discard = []
        # Co każdy gracz wie o stosie odrzuconych: liczba kart każdego rodzaju
        self.known_discards = [[0] * NUM_CARD_TYPES for _ in range(num_players)]
        # Karty na stosie, które widzieli wszyscy
        self.public_discards = [0] * NUM_CARD_TYPES
        for player in range(num_players):
            self._draw_up(player)
        self.current = self.rng.randrange(num_players)
        self.winner = None
        self.turns = 0  # liczba wykonanych tur

    @property
    def num_players(self):
        return len(self.bodies)

    def view(self, player):
        """To, co widzi dany gracz."""
        return PlayerView(
            player=player,
            bodies=self.bodies,
            hand=self.hands[player],
            hand_sizes=[len(hand) for hand in self.hands],
            deck_size=len(self.deck),
            discard_size=len(self.discard),
            known_discards=self.known_discards[player],
            public_discards=self.public_discards,
            organ_on_opponent=self.organ_on_opponent,
        )

    def legal_moves(self):
        """Legalne ruchy gracza, którego jest tura."""
        if self.winner is not None:
            return []
        return self.view(self.current).legal_moves()

    def play(self, move, check=True):
        """Wykonuje całą turę: ruch, sprawdzenie wygranej, dobranie kart.

        check=False pomija sprawdzanie legalności. Używać tylko, gdy ruch
        pochodzi prosto z listy legal_moves (np. w treningu, dla szybkości).
        """
        if self.winner is not None:
            raise ValueError("Partia jest już skończona")
        if check and move not in self.legal_moves():
            raise ValueError(f"Nielegalny ruch: {move}")

        player = self.current
        for card in move.cards:
            self.hands[player].remove(card)

        if move.kind == DISCARD:
            # Odrzucamy zakryte: wie o nich tylko odrzucający.
            self._discard_hidden(player, move.cards)
        elif move.kind == PLAY_GLOVE:
            self._discard_visible(move.cards)
            for other in range(self.num_players):
                if other != player:
                    self._discard_hidden(other, self.hands[other])
                    self.hands[other] = []
        else:
            self._discard_visible(apply_to_bodies(self.bodies, player, move))

        self.turns += 1

        # Wygrana jest natychmiastowa i może trafić się komuś w cudzej turze.
        for index, body in enumerate(self.bodies):
            if has_won(body):
                self.winner = index
                return

        self._draw_up(player)
        self.current = (player + 1) % self.num_players

    def _discard_visible(self, cards):
        for card in cards:
            self.discard.append(card)
            self.public_discards[card] += 1
            for known in self.known_discards:
                known[card] += 1

    def _discard_hidden(self, player, cards):
        for card in cards:
            self.discard.append(card)
            self.known_discards[player][card] += 1

    def _draw_up(self, player):
        """Dobiera karty do 3. Pusta talia: tasujemy stos i dobieramy dalej."""
        hand = self.hands[player]
        while len(hand) < HAND_SIZE:
            if not self.deck:
                self._reshuffle()
            if not self.deck:
                return  # nie ma już żadnych kart: gracz ma tyle, ile dobrał
            hand.append(self.deck.pop())
        hand.sort()

    def _reshuffle(self):
        self.deck = self.discard
        self.discard = []
        self.rng.shuffle(self.deck)
        # Znane odrzucone karty wróciły do talii, więc wiedza o stosie znika.
        self.known_discards = [[0] * NUM_CARD_TYPES for _ in range(self.num_players)]
        self.public_discards = [0] * NUM_CARD_TYPES

    def copy(self, rng=None):
        """Niezależna kopia partii (np. do sprawdzania ruchów w przód)."""
        new = Game.__new__(Game)
        if rng is None:
            rng = random.Random()
            rng.setstate(self.rng.getstate())
        new.rng = rng
        new.organ_on_opponent = self.organ_on_opponent
        new.bodies = copy_bodies(self.bodies)
        new.hands = [list(hand) for hand in self.hands]
        new.deck = list(self.deck)
        new.discard = list(self.discard)
        new.known_discards = [list(known) for known in self.known_discards]
        new.public_discards = list(self.public_discards)
        new.current = self.current
        new.winner = self.winner
        new.turns = self.turns
        return new


def sample_game(view, rng):
    """Losuje pełną partię zgodną z tym, co widzi gracz na ruchu.

    Karty, których gracz nie widzi, są rozdawane losowo między ręce innych,
    talię i zakrytą część stosu. Tak powstają symulacje dla doradcy: nikt
    niczego nie podgląda.
    """
    unknown = []
    for card, count in enumerate(view.unknown_counts()):
        if count < 0:
            raise ValueError("Za dużo kart jednego rodzaju: stan stołu jest niemożliwy")
        unknown.extend([card] * count)
    rng.shuffle(unknown)

    game = Game.__new__(Game)
    game.rng = rng
    game.organ_on_opponent = view.organ_on_opponent
    game.bodies = copy_bodies(view.bodies)
    game.hands = []
    for player in range(view.num_players):
        if player == view.player:
            game.hands.append(sorted(view.hand))
        else:
            size = view.hand_sizes[player]
            game.hands.append(sorted(unknown[:size]))
            unknown = unknown[size:]
    game.deck = unknown[: view.deck_size]
    game.discard = unknown[view.deck_size :]
    hidden = list(game.discard)  # zakryte odrzucenia, których patrzący nie zna
    for card, count in enumerate(view.known_discards):
        game.discard.extend([card] * count)
    if len(game.deck) != view.deck_size or len(game.discard) != view.discard_size:
        raise ValueError("Liczby kart w talii, na stosie i na rękach się nie zgadzają")
    # Każdy zna karty, które widzieli wszyscy. Prywatna wiedza patrzącego
    # (co sam odrzucił) zostaje tylko jego.
    game.public_discards = list(view.public_discards)
    game.known_discards = [list(view.public_discards) for _ in range(view.num_players)]
    game.known_discards[view.player] = list(view.known_discards)
    if view.num_players == 2:
        # Przy 2 graczach wszystko, czego ja nie znam, odrzucił przeciwnik.
        for card in hidden:
            game.known_discards[1 - view.player][card] += 1
    game.current = view.player
    game.winner = None
    game.turns = 0
    return game


def check_invariants(game):
    """Sprawdza niezmienniki silnika. Używane w testach i długich próbach."""
    everything = list(game.deck) + list(game.discard) + cards_on_table(game.bodies)
    for hand in game.hands:
        everything += hand
    assert len(everything) == DECK_SIZE, "kart musi być 68"
    for card in range(NUM_CARD_TYPES):
        assert everything.count(card) == CARD_COUNTS[card], f"zła liczba kart {card}"

    winners = []
    for player, body in enumerate(game.bodies):
        assert len(body) == NUM_COLORS
        for lying in body:
            if lying is None:
                continue
            kinds = [card // 5 for card in lying]
            # nic, wirus, szczepionka albo dwie szczepionki
            assert kinds in ([], [1], [2], [2, 2]), f"złe karty na organie: {lying}"
        if has_won(body):
            winners.append(player)
    assert winners == ([] if game.winner is None else [game.winner])

    for player in range(game.num_players):
        for card in range(NUM_CARD_TYPES):
            assert game.known_discards[player][card] <= game.discard.count(card)
            assert game.public_discards[card] <= game.known_discards[player][card]
    if game.winner is None:
        assert game.legal_moves(), "gracz na ruchu musi mieć legalny ruch"
