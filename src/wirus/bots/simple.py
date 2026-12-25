"""Bot losowy i bot regułowy. Oba dostają tylko PlayerView, więc nie podglądają.

Każdy bot ma jedną metodę: choose(view, moves) -> wybrany ruch z listy moves.
"""

from wirus.engine.body import (
    HEALTHY_TO_WIN, IMMUNE, INFECTED, STERILE, VACCINATED, healthy_count, organ_state,
)  # fmt: skip
from wirus.engine.cards import ORGAN, THERAPY, VACCINE, VIRUS, WILD, color_of, kind_of
from wirus.engine.effects import apply_to_bodies, copy_bodies
from wirus.engine.moves import DISCARD, DRAW, PLAY_GLOVE


class RandomBot:
    """Gra dowolny legalny ruch."""

    name = "losowy"

    def __init__(self, rng):
        self.rng = rng

    def choose(self, view, moves):
        return self.rng.choice(moves)


class RuleBot:
    """Ręcznie napisane reguły: przeciwnik do treningu i punkt odniesienia.

    Dla każdego zagrania sprawdza, jak będzie wyglądał stół, i daje mu punkty:
    dobre są moje zdrowe organy, złe są zdrowe organy przeciwników. Gdy żadne
    zagranie nie poprawia sytuacji, odrzuca najmniej przydatne karty.

    Te reguły to pomysł na przeciwnika. Sieć ich nie dostaje.
    """

    name = "regułowy"

    # Ile wart jest organ w danym stanie
    ORGAN_VALUE = {INFECTED: 1.0, STERILE: 3.0, VACCINATED: 4.0, IMMUNE: 5.5}
    WIN_VALUE = 1000.0
    GLOVE_VALUE = 1.5  # przeciwnicy tracą rękę i jedną turę

    def __init__(self, rng):
        self.rng = rng

    def choose(self, view, moves):
        now = self._table_value(view.bodies, view.player)
        best_score = None
        best_moves = []
        for move in moves:
            score = self._move_score(view, move, now)
            if best_score is None or score > best_score:
                best_score = score
                best_moves = [move]
            elif score == best_score:
                best_moves.append(move)
        return self.rng.choice(best_moves)

    def _move_score(self, view, move, now):
        if move.kind == DRAW:
            return 0.0
        if move.kind == DISCARD:
            return self._discard_score(view, move)
        if move.kind == PLAY_GLOVE:
            return self.GLOVE_VALUE
        bodies = copy_bodies(view.bodies)
        apply_to_bodies(bodies, view.player, move)
        return self._table_value(bodies, view.player) - now

    def _table_value(self, bodies, player):
        """Moja sytuacja minus sytuacja najgroźniejszego przeciwnika."""
        mine = self._body_value(bodies[player])
        others = [self._body_value(b) for i, b in enumerate(bodies) if i != player]
        # Mała część sumy sprawia, że szkodzenie słabszym też coś daje.
        return mine - max(others) - 0.1 * sum(others)

    def _body_value(self, body):
        healthy = healthy_count(body)
        if healthy >= HEALTHY_TO_WIN:
            return self.WIN_VALUE
        value = float(healthy * healthy) * 0.5  # im bliżej wygranej, tym ważniejsze
        for lying in body:
            if lying is not None:
                value += self.ORGAN_VALUE[organ_state(lying)]
        return value

    def _discard_score(self, view, move):
        """Odrzucanie: lekko dodatnie za zbędne karty, ujemne za przydatne."""
        score = 0.0
        remaining = list(view.hand)
        for card in move.cards:
            remaining.remove(card)
            score += 0.3 - self._card_usefulness(view, card, remaining)
        return score

    def _card_usefulness(self, view, card, remaining):
        """Od 0 (śmieć) do 1 (warto trzymać)."""
        if card in remaining:
            return 0.1  # drugi egzemplarz tej samej karty
        kind = kind_of(card)
        if kind == THERAPY:
            return 0.5
        color = color_of(card)
        if color == WILD:
            return 1.0
        mine = view.bodies[view.player]
        if kind == ORGAN:
            return 0.0 if mine[color] is not None else 1.0
        if kind == VACCINE:
            lying = mine[color]
            useful = lying is not None and organ_state(lying) != IMMUNE
            return 0.7 if useful else 0.2
        if kind == VIRUS:
            for player, body in enumerate(view.bodies):
                lying = body[color]
                if player != view.player and lying is not None and organ_state(lying) != IMMUNE:
                    return 0.7
            return 0.3
        return 0.0
