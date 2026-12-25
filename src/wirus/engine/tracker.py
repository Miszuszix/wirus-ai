"""Śledzenie prawdziwej partii oczami jednego gracza (dla doradcy).

Silnik (Game) zna wszystkie karty. Tracker zna tylko to, co widać przy stole:
ciała, moją rękę, liczby kart i odrzucone karty, które widziałem. Ruchy
wszystkich graczy trzeba mu podawać.
"""

import copy

from wirus.engine.body import empty_body, has_won
from wirus.engine.cards import (
    CARD_NAMES, DECK_SIZE, MEDICAL_ERROR, NUM_CARD_TYPES, THERAPY, TRANSPLANT, kind_of,
)  # fmt: skip
from wirus.engine.effects import apply_to_bodies
from wirus.engine.game import HAND_SIZE, PlayerView
from wirus.engine.moves import DISCARD, DRAW, PLAY_GLOVE, Move, legal_moves


class TableError(ValueError):
    """Podane dane nie pasują do sytuacji na stole."""


class TableTracker:
    def __init__(self, num_players, me, hand, first_player):
        self.me = me
        self.bodies = [empty_body() for _ in range(num_players)]
        self.hand = sorted(hand)
        self.hand_sizes = [HAND_SIZE] * num_players
        self.deck_size = DECK_SIZE - HAND_SIZE * num_players
        self.discard_size = 0
        self.known_discards = [0] * NUM_CARD_TYPES
        self.public_discards = [0] * NUM_CARD_TYPES
        self.current = first_player
        self.winner = None
        self.last_draw_count = 0  # ile kart dobrano w ostatniej turze
        if len(hand) != HAND_SIZE:
            raise TableError("Na start trzeba podać 3 karty")
        self._check_card_counts()

    @property
    def num_players(self):
        return len(self.bodies)

    def view(self):
        """Mój widok, taki sam, jaki dostają boty."""
        return PlayerView(
            player=self.me,
            bodies=self.bodies,
            hand=self.hand,
            hand_sizes=self.hand_sizes,
            deck_size=self.deck_size,
            discard_size=self.discard_size,
            known_discards=self.known_discards,
            public_discards=self.public_discards,
        )

    def copy(self):
        return copy.deepcopy(self)

    def plays_with_card(self, card):
        """Legalne zagrania danej karty przez gracza na ruchu (bez odrzucania)."""
        moves = legal_moves(self.bodies, [card], self.hand_sizes, self.current)
        return [move for move in moves if move.kind != DISCARD]

    def can_have_no_effect(self, card):
        """Czy gracz na ruchu mógł zagrać tę terapię tak, że nic się nie zmieniło."""
        if kind_of(card) != THERAPY:
            return False
        if not self.plays_with_card(card):
            return True
        others = [body for i, body in enumerate(self.bodies) if i != self.current]
        if card == MEDICAL_ERROR:
            return self.bodies[self.current] in others  # zamiana identycznych ciał
        if card == TRANSPLANT:
            # Zamiana dwóch identycznych organów (uodpornionych nie wolno)
            for i, first in enumerate(self.bodies):
                for second in self.bodies[i + 1 :]:
                    for lying1, lying2 in zip(first, second):
                        if lying1 is not None and lying1 == lying2 and len(lying1) < 2:
                            return True
        return False

    def preview(self, move):
        """Co się stanie po moim ruchu: (ile kart dobiorę, czy partia się skończy)."""
        trial = self.copy()
        trial._play(move, None)
        return trial.last_draw_count, trial.winner is not None

    def play(self, move, drawn=()):
        """Zapisuje całą turę gracza, który jest na ruchu.

        Dla moich ruchów drawn to karty, które dobrałem. Dla cudzych odrzuceń
        podaje się tylko liczbę kart: patrz discard_hidden. Gdy dane są
        niemożliwe, zgłasza TableError i niczego nie zmienia.
        """
        backup = copy.deepcopy(self.__dict__)
        try:
            self._play(move, drawn)
        except TableError:
            self.__dict__ = backup
            raise

    def discard_hidden(self, count):
        """Inny gracz odrzucił zakryte karty: znam tylko ich liczbę."""
        if self.current == self.me:
            raise TableError("Własne odrzucenie trzeba podać z kartami")
        if self.winner is not None or not 1 <= count <= self.hand_sizes[self.current]:
            raise TableError("Można odrzucić od 1 do 3 kart")
        self.hand_sizes[self.current] -= count
        self.discard_size += count
        self._finish_turn(())

    def play_without_effect(self, card):
        """Inny gracz zagrał terapię, która nic nie zmieniła, ale ją widziałem."""
        if self.current == self.me or not self.can_have_no_effect(card):
            raise TableError("Ta karta nie jest terapią bez efektu")
        if self.view().unknown_counts()[card] < 1 or self.hand_sizes[self.current] < 1:
            raise TableError(f"Gracz nie może mieć tej karty: {CARD_NAMES[card]}")
        self.hand_sizes[self.current] -= 1
        self._discard_visible([card])
        self._finish_turn(())

    def _play(self, move, drawn):
        if self.winner is not None:
            raise TableError("Partia jest już skończona")
        player = self.current
        if player == self.me:
            if move not in self.view().legal_moves():
                raise TableError("Tego ruchu nie możesz teraz zrobić")
            for card in move.cards:
                self.hand.remove(card)
        elif move.kind == DRAW:
            if self.hand_sizes[player] != 0:
                raise TableError("Ten gracz ma karty na ręce, musi coś zrobić")
        else:
            card = move.cards[0]
            if move not in self.plays_with_card(card):
                raise TableError("Tego ruchu nie wolno teraz zrobić")
            if self.view().unknown_counts()[card] < 1:
                raise TableError(
                    f"{CARD_NAMES[card]}: widzisz już wszystkie takie karty, więc ktoś się pomylił"
                )
        self.hand_sizes[player] -= len(move.cards)

        if move.kind == DISCARD:
            self._discard_mine(move.cards)
        elif move.kind == PLAY_GLOVE:
            self._discard_visible(move.cards)
            self._apply_glove(player)
        else:
            self._discard_visible(apply_to_bodies(self.bodies, player, move))
        self._finish_turn(drawn)

    def _apply_glove(self, player):
        for other in range(self.num_players):
            if other == player:
                continue
            if other == self.me:
                self._discard_mine(self.hand)
                self.hand = []
            else:
                self.discard_size += self.hand_sizes[other]
            self.hand_sizes[other] = 0

    def _discard_visible(self, cards):
        for card in cards:
            self.discard_size += 1
            self.known_discards[card] += 1
            self.public_discards[card] += 1

    def _discard_mine(self, cards):
        for card in cards:
            self.discard_size += 1
            self.known_discards[card] += 1

    def _finish_turn(self, drawn):
        """Wygrana, dobranie kart i przejście do następnego gracza.

        drawn=None oznacza próbę na kopii: liczymy karty, ale ich nie znamy.
        """
        self.last_draw_count = 0
        for player, body in enumerate(self.bodies):
            if has_won(body):
                self.winner = player
                return
        player = self.current
        count = 0
        while self.hand_sizes[player] < HAND_SIZE:
            if self.deck_size == 0:
                # Tasowanie stosu: wszystko, co o nim wiedziałem, przepada.
                self.deck_size = self.discard_size
                self.discard_size = 0
                self.known_discards = [0] * NUM_CARD_TYPES
                self.public_discards = [0] * NUM_CARD_TYPES
            if self.deck_size == 0:
                break
            self.deck_size -= 1
            self.hand_sizes[player] += 1
            count += 1
        self.last_draw_count = count
        if player == self.me and drawn is not None:
            if len(drawn) != count:
                raise TableError(f"Trzeba podać tyle dobranych kart: {count}")
            self.hand = sorted(self.hand + list(drawn))
            self._check_card_counts()
        self.current = (player + 1) % self.num_players

    def _check_card_counts(self):
        for card, count in enumerate(self.view().unknown_counts()):
            if count < 0:
                raise TableError(f"Za dużo kart w grze: {CARD_NAMES[card]}")


__all__ = ["Move", "TableError", "TableTracker"]
