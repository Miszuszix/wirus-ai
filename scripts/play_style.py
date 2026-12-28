"""Styl gry modeli 1 na 1: co zagrywają, co trzymają, co odrzucają, czym kończą.

Użycie: uv run python scripts/play_style.py MODEL MODEL ... --against self --games 5000
Każdy model to jedna kolumna, więc łatwo porównać sieci z różnych ziaren.
--against self: model gra ze swoją kopią, w innym wypadku ze wskazanym botem.
Liczymy tylko ruchy ocenianego modelu, bez dobierania po Rękawicy.
"""

import argparse
import random
from collections import Counter

from wirus.bots.arena import MAX_TURNS, make_bot, run_jobs
from wirus.engine.body import healthy_count
from wirus.engine.cards import CARD_NAMES, THERAPY, WILD, color_of, kind_of
from wirus.engine.game import Game
from wirus.engine.moves import (
    DISCARD, DRAW, PLAY_EPIDEMIC, PLAY_ERROR, PLAY_GLOVE, PLAY_ORGAN, PLAY_THIEF,
    PLAY_TRANSPLANT, PLAY_VACCINE, PLAY_VIRUS,
)  # fmt: skip

ME = 0  # oceniany model siedzi zawsze tu, zaczynający jest losowy
CHECK_TURN = 5  # po tylu swoich turach zaglądamy na stół

MOVE_NAMES = {
    PLAY_ORGAN: "organ",
    PLAY_VIRUS: "wirus",
    PLAY_VACCINE: "szczepionka",
    PLAY_TRANSPLANT: "Przeszczep",
    PLAY_THIEF: "Złodziej",
    PLAY_EPIDEMIC: "Epidemia",
    PLAY_GLOVE: "Rękawica",
    PLAY_ERROR: "Błąd lekarski",
    DISCARD: "odrzucenie",
}
MOVE_LABELS = [
    "organ", "wirus na cudzy", "wirus na swój", "szczepionka na swój",
    "szczepionka na cudzy", "Przeszczep", "Złodziej", "Epidemia", "Rękawica",
    "Błąd lekarski", "odrzucenie",
]  # fmt: skip
CARD_LABELS = [
    "organ", "organ wielokolorowy", "wirus", "wirus wielokolorowy", "szczepionka",
    "szczepionka wielokolorowa", *CARD_NAMES[15:],
]  # fmt: skip


def move_label(move, player):
    name = MOVE_NAMES[move.kind]
    if move.kind in (PLAY_VIRUS, PLAY_VACCINE):
        name += " na swój" if move.targets[0][0] == player else " na cudzy"
    return name


def card_label(card):
    if kind_of(card) == THERAPY:
        return CARD_NAMES[card]
    name = ("organ", "wirus", "szczepionka")[kind_of(card)]
    if color_of(card) == WILD:
        name += " wielokolorowy" if name != "szczepionka" else " wielokolorowa"
    return name


class HandHistory:
    """Pamięta, w której swojej turze gracz pierwszy raz miał każdą kartę."""

    def __init__(self, stats):
        self.stats = stats
        self.cards = []  # pary (karta, numer tury), od najstarszej

    def update(self, hand, turn):
        """Porównuje pamięć z ręką na początku tury."""
        missing = list(hand)
        kept = []
        for card, since in self.cards:
            if card in missing:
                missing.remove(card)
                kept.append((card, since))
            else:
                self.stats["los", card_label(card), "stracona"] += 1  # Rękawica
        self.cards = kept
        for card in missing:
            self.cards.append((card, turn))
            self.stats["dostane", card_label(card)] += 1

    def leave(self, cards, turn, fate):
        for card in cards:
            place = [known for known, _ in self.cards].index(card)
            _, since = self.cards.pop(place)
            self.stats["los", card_label(card), fate] += 1
            self.stats["tury na ręce", card_label(card), fate] += turn - since


def play_part(job):
    model, opponent, seeds = job
    rng = random.Random(f"boty-{seeds[0]}")
    bots = [make_bot(model, rng), make_bot(opponent, rng)]
    stats = Counter()
    for seed in seeds:
        game = Game(2, random.Random(f"styl-{seed}"))
        history = HandHistory(stats)
        my_turn = 0
        while game.winner is None and game.turns < MAX_TURNS:
            player = game.current
            view = game.view(player)
            moves = view.legal_moves()
            move = moves[0] if len(moves) == 1 else bots[player].choose(view, moves)
            if player == ME:
                my_turn += 1
                history.update(view.hand, my_turn)
                if move.kind != DRAW:
                    stats["ruchy"] += 1
                    stats["ruch", move_label(move, ME)] += 1
                    for label in {move_label(option, ME) for option in moves}:
                        stats["możliwy", label] += 1
                    fate = "odrzucona" if move.kind == DISCARD else "zagrana"
                    history.leave(move.cards, my_turn, fate)
            game.play(move, check=False)
            if player == ME and my_turn == CHECK_TURN:
                stats["stoły"] += 1
                stats["organy na stole"] += sum(lying is not None for lying in game.bodies[ME])
                stats["zdrowe na stole"] += healthy_count(game.bodies[ME])
        for card, _ in history.cards:
            stats["los", card_label(card), "na ręce w końcu"] += 1
        stats["partie"] += 1
        stats["tury"] += my_turn
        if game.winner == ME:
            stats["wygrane"] += 1
            by_me = player == ME
            stats["koniec", move_label(move, ME) if by_me else "ruch przeciwnika"] += 1
    return stats


def share(part, whole):
    return f"{100 * part / whole:.1f}%" if whole else "-"


def print_table(title, labels, columns):
    """columns: funkcja (statystyki, etykieta) -> tekst, liczona dla każdego modelu."""
    all_stats, cell = columns
    print(f"\n{title}")
    for label in labels:
        print(f"  {label:28}" + "".join(f"{cell(s, label):>22}" for s in all_stats))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("models", nargs="+")
    parser.add_argument("--against", default="self", help="self, random, rules albo plik .npz")
    parser.add_argument("--games", type=int, default=5000)
    parser.add_argument("--seed", type=int, default=8_000_000)
    parser.add_argument("--processes", type=int, default=4)
    args = parser.parse_args()

    seeds = range(args.seed, args.seed + args.games)
    parts = args.processes
    jobs = []
    for model in args.models:
        opponent = model if args.against == "self" else args.against
        jobs += [(model, opponent, seeds[part::parts]) for part in range(parts)]
    results = run_jobs(play_part, jobs, args.processes)
    all_stats = []
    for number in range(len(args.models)):
        all_stats.append(sum(results[number * parts : (number + 1) * parts], Counter()))

    print(f"przeciwnik: {args.against}, partii na model: {args.games}")
    for number, model in enumerate(args.models, start=1):
        print(f"  kolumna {number}: {model}")
    print_table("Ogólnie", ["wygrane", "tur na partię"], (all_stats, general))
    print_table(
        f"Stół po {CHECK_TURN} swoich turach (średnio)",
        ["organy na stole", "zdrowe na stole"],
        (all_stats, lambda s, label: f"{s[label] / max(1, s['stoły']):.2f}"),
    )
    print_table(
        "Udział w ruchach / jak często zagrywa, gdy może",
        MOVE_LABELS,
        (all_stats, lambda s, m: f"{share(s['ruch', m], s['ruchy'])} / "
         f"{share(s['ruch', m], s['możliwy', m])}"),
    )  # fmt: skip
    print_table("Los karty: zagrana / odrzucona", CARD_LABELS, (all_stats, card_fate))
    print_table("Ile tur karta czekała na zagranie (średnio)", CARD_LABELS, (all_stats, card_wait))
    print_table(
        "Czym kończy wygrane partie",
        [*MOVE_LABELS, "ruch przeciwnika"],
        (all_stats, lambda s, m: share(s["koniec", m], s["wygrane"])),
    )


def general(stats, label):
    if label == "wygrane":
        return share(stats["wygrane"], stats["partie"])
    return f"{stats['tury'] / stats['partie']:.1f}"


def card_fate(stats, card):
    received = stats["dostane", card]
    played, discarded = stats["los", card, "zagrana"], stats["los", card, "odrzucona"]
    return f"{share(played, received)} / {share(discarded, received)}"


def card_wait(stats, card):
    played = stats["los", card, "zagrana"]
    return f"{stats['tury na ręce', card, 'zagrana'] / played:.1f}" if played else "-"


if __name__ == "__main__":
    main()
