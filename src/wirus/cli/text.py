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


def place_text(name, color):
    """Czyj to organ. Gracz przy klawiaturze nazywa się zawsze "Ty"."""
    if name == "Ty":
        return f"Twój organ {COLOR_NAMES[color]}"
    return f"organ {COLOR_NAMES[color]} u: {name}"


def move_text(move, names):
    """Opis ruchu, names to nazwy graczy w kolejności przy stole."""
    if move.kind == DISCARD:
        return "odrzuca: " + hand_text(move.cards)
    if move.kind == DRAW:
        return "ma pustą rękę, tylko dobiera karty"
    if move.kind == PLAY_GLOVE:
        return "Rękawica lateksowa: wszyscy inni tracą karty z ręki"
    if move.kind == PLAY_ERROR:
        name = names[move.targets[0][0]]
        return "Błąd lekarski: zamiana całych ciał " + ("z Tobą" if name == "Ty" else f"z: {name}")
    if move.kind == PLAY_EPIDEMIC:
        steps = [
            f"wirus z własnego organu {COLOR_NAMES[own]} -> {place_text(names[player], color)}"
            for own, player, color in move.targets
        ]
        return "Epidemia: " + "; ".join(steps)
    if move.kind == PLAY_TRANSPLANT:
        parts = [place_text(names[player], color) for player, color in move.targets]
        return "Przeszczep: " + " <-> ".join(parts)
    player, color = move.targets[0]
    if move.kind == PLAY_ORGAN:
        where = "u Ciebie" if names[player] == "Ty" else f"u: {names[player]}"
        return f"kładzie {CARD_NAMES[move.cards[0]]} {where}"
    if move.kind == PLAY_THIEF:
        return f"Złodziej: kradnie {place_text(names[player], color)}"
    # wirus albo szczepionka
    return f"{CARD_NAMES[move.cards[0]]} na {place_text(names[player], color)}"


def public_move_text(move, names):
    """Opis ruchu dla innych graczy: odrzucone karty są zakryte."""
    if move.kind == DISCARD:
        return f"odrzuca zakryte karty: {len(move.cards)}"
    return move_text(move, names)


def stats_table(stats, names, limit=None):
    """Tabela ruchów z szansą wygranej i statystykami z symulacji."""
    lines = [
        "  nr  wygrana (niepewność)  sieć  moje/jego zdrowe  zepsute  ruch",
    ]
    for number, stat in enumerate(stats[:limit], start=1):
        low, high = stat.interval
        games = max(1, stat.games)
        lines.append(
            f"  {number:>2}  {stat.win_share:>5.0%} ({low:.0%}-{high:.0%})".ljust(28)
            + f"{stat.network:>4.0%}  "
            + f"{stat.my_healthy / games:.1f} / {stat.best_other_healthy / games:.1f}".ljust(18)
            + f"{stat.spoiled / games:>5.0%}    {move_text(stat.move, names)}"
        )
    return "\n".join(lines)


STATS_LEGEND = (
    "  wygrana: odsetek wygranych symulacji (w nawiasie 95% przedział)\n"
    "  sieć: jak chętnie zagrałaby ten ruch sama sieć, bez symulacji\n"
    "  moje/jego zdrowe: średnio zdrowych organów po 3 kolejkach, moich i najlepszego przeciwnika\n"
    "  zepsute: jak często do mojej następnej tury ubywa mi zdrowych organów"
)


def explain_best(stats, names, clearly_worse, network_says_yes):
    """Krótkie "dlaczego": porównanie najlepszego ruchu z następnymi."""
    best = stats[0]
    if len(stats) == 1:
        return "  To jedyny ruch."
    similar = []
    for number, stat in enumerate(stats[1:], start=2):
        if clearly_worse(stat, best):
            break
        similar.append(str(number))
    lines = []
    if similar:
        if best.network >= network_says_yes:
            reason = "Spośród nich nr 1 najchętniej gra sieć."
        else:
            reason = "Sieć żadnego z nich nie poleca, więc nr 1 ma po prostu najwyższy wynik."
        lines.append(
            "  Symulacje nie rozróżniają nr 1 od ruchów nr: "
            + ", ".join(similar[:5])
            + ". "
            + reason
        )
    other = stats[1]
    healthy = best.my_healthy / best.games - other.my_healthy / other.games
    rival = best.best_other_healthy / best.games - other.best_other_healthy / other.games
    spoiled = best.spoiled / best.games - other.spoiled / other.games
    lines.append(
        f"  Nr 1 w porównaniu z nr 2 ({move_text(other.move, names)}):\n"
        f"    szansa wygranej {100 * (best.win_share - other.win_share):+.0f} pkt proc., "
        f"moje zdrowe organy {healthy:+.1f}, przeciwnika {rival:+.1f}, "
        f"zepsute {100 * spoiled:+.0f} pkt proc."
    )
    return "\n".join(lines)
