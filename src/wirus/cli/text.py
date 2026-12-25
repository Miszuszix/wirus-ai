"""Zamiana stanu gry i ruchów na czytelny tekst po polsku."""

from wirus.engine.body import (
    HEALTHY_TO_WIN, IMMUNE, INFECTED, STERILE, healthy_count, organ_state,
)  # fmt: skip
from wirus.engine.cards import CARD_NAMES, COLOR_NAMES
from wirus.engine.moves import (
    DISCARD, DRAW, PLAY_EPIDEMIC, PLAY_ERROR, PLAY_GLOVE, PLAY_ORGAN, PLAY_THIEF,
    PLAY_TRANSPLANT,
)  # fmt: skip


def organ_text(color, lying):
    """Np. "czerwony [zarażony: wirus wielokolorowy]"."""
    state = organ_state(lying)
    if state == STERILE:
        return f"{COLOR_NAMES[color]} [sterylny]"
    if state == IMMUNE:
        return f"{COLOR_NAMES[color]} [UODPORNIONY]"
    word = "ZARAŻONY" if state == INFECTED else "zaszczepiony"
    return f"{COLOR_NAMES[color]} [{word}: {CARD_NAMES[lying[0]]}]"


def body_text(body):
    organs = [organ_text(c, lying) for c, lying in enumerate(body) if lying is not None]
    if not organs:
        return "(puste ciało)"
    return ", ".join(organs) + f"  -> zdrowe {healthy_count(body)}/{HEALTHY_TO_WIN}"


def hand_text(hand):
    return ", ".join(CARD_NAMES[card] for card in hand) if hand else "(pusta ręka)"


def move_text(move, names):
    """Opis ruchu, names to nazwy graczy w kolejności przy stole."""
    if move.kind == DISCARD:
        return "odrzuca: " + hand_text(move.cards)
    if move.kind == DRAW:
        return "ma pustą rękę, tylko dobiera karty"
    if move.kind == PLAY_GLOVE:
        return "Rękawica lateksowa: wszyscy inni tracą karty z ręki"
    if move.kind == PLAY_ERROR:
        return f"Błąd lekarski: zamiana całych ciał z: {names[move.targets[0][0]]}"
    if move.kind == PLAY_EPIDEMIC:
        steps = [
            f"wirus z mojego: {COLOR_NAMES[own]} -> {names[player]}: {COLOR_NAMES[color]}"
            for own, player, color in move.targets
        ]
        return "Epidemia: " + "; ".join(steps)
    if move.kind == PLAY_TRANSPLANT:
        parts = [f"{names[player]}: {COLOR_NAMES[color]}" for player, color in move.targets]
        return "Przeszczep: " + " <-> ".join(parts)
    player, color = move.targets[0]
    if move.kind == PLAY_ORGAN:
        return f"kładzie {CARD_NAMES[move.cards[0]]} u: {names[player]}"
    if move.kind == PLAY_THIEF:
        return f"Złodziej: zabiera od {names[player]} organ {COLOR_NAMES[color]}"
    # wirus albo szczepionka
    return f"{CARD_NAMES[move.cards[0]]} na {names[player]}: {COLOR_NAMES[color]}"


def public_move_text(move, names):
    """Opis ruchu dla innych graczy: odrzucone karty są zakryte."""
    if move.kind == DISCARD:
        return f"odrzuca zakryte karty: {len(move.cards)}"
    return move_text(move, names)


def stats_table(stats, names, limit=None):
    """Tabela ruchów z szansą wygranej i statystykami z symulacji."""
    lines = [
        "  nr  wygrana (niepewność)  moje/jego zdrowe  zepsute  ruch",
    ]
    for number, stat in enumerate(stats[:limit], start=1):
        low, high = stat.interval
        games = max(1, stat.games)
        lines.append(
            f"  {number:>2}  {stat.win_share:>5.0%} ({low:.0%}-{high:.0%})".ljust(28)
            + f"{stat.my_healthy / games:.1f} / {stat.best_other_healthy / games:.1f}".ljust(18)
            + f"{stat.spoiled / games:>5.0%}    {move_text(stat.move, names)}"
        )
    return "\n".join(lines)


STATS_LEGEND = (
    "  wygrana: odsetek wygranych symulacji (w nawiasie 95% przedział)\n"
    "  moje/jego zdrowe: średnio zdrowych organów po 3 kolejkach, moich i najlepszego przeciwnika\n"
    "  zepsute: jak często do mojej następnej tury ubywa mi zdrowych organów"
)
