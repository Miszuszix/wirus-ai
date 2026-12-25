"""Sprawdza, czyje decyzje są najlepsze: sieci, symulacji czy połączenia obu.

Całe partie mają za dużo szumu, żeby zobaczyć małą różnicę. Dlatego bierzemy
losowe sytuacje z partii i pytamy każdą metodę o ruch. Gdy wybory się różnią,
oceniamy je dużą liczbą świeżych symulacji (innych niż te, z których korzystała
metoda). Wynik: ile punktów procentowych wygranej zyskuje średnio jedna decyzja
w porównaniu z samą siecią.

Użycie: uv run python scripts/measure_decisions.py MODEL [--players 6] --minutes 30
"""

import argparse
import math
import random
import time

from wirus.engine.game import Game
from wirus.rl.advisor import Advisor, simulate
from wirus.rl.model_bot import ModelBot


def random_position(bot, rng, players):
    """Losowa sytuacja z partii model kontra model, w której jest wybór."""
    while True:
        game = Game(players, rng)
        stop = rng.randrange(1, 15 * players)
        while game.winner is None:
            moves = game.legal_moves()
            if game.turns >= stop and len(moves) > 1:
                return game.view(game.current), moves
            view = game.view(game.current)
            game.play(moves[0] if len(moves) == 1 else bot.choose(view, moves), check=False)


def average(values):
    """Średnia i połowa szerokości 95% przedziału, w punktach procentowych."""
    n = len(values)
    mean = sum(values) / n
    spread = math.sqrt(sum((v - mean) ** 2 for v in values) / max(1, n - 1) / n)
    return 100 * mean, 196 * spread


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("model")
    parser.add_argument("--players", type=int, default=2)
    parser.add_argument("--minutes", type=float, default=30)
    parser.add_argument("--budgets", type=int, nargs="+", default=[1500, 8000])
    parser.add_argument("--truth", type=int, default=1500, help="świeże symulacje na ruch")
    parser.add_argument("--seed", type=int, default=0)
    args = parser.parse_args()

    rng = random.Random(f"decyzje-{args.seed}")
    bot = ModelBot(args.model, rng)
    advisor = Advisor(args.model, processes=1, seed=args.seed + 1)
    gains = {}
    changed = {}
    start = last_print = time.time()
    positions = 0
    while time.time() - start < args.minutes * 60:
        view, moves = random_position(bot, rng, args.players)
        network_move = bot.choose(view, moves)
        choices = {}
        for budget in args.budgets:
            # Budżet to łączna liczba symulacji na decyzję, tak jak w doradcy.
            stats = advisor.evaluate(view, seconds=1e9, max_games=budget)
            finalists = [s for s in stats if s.games == max(t.games for t in stats)]
            choices[f"{budget} symulacji, najwyższy wynik"] = max(
                finalists, key=lambda s: s.win_share
            ).move
            choices[f"{budget} symulacji + zdanie sieci"] = stats[0].move
        contenders = {network_move, *choices.values()}
        shares = {network_move: 0.0}
        if len(contenders) > 1:
            seeds = [rng.randrange(2**60) for _ in range(args.truth)]
            for move in contenders:
                shares[move] = sum(simulate(view, move, bot, s)[0] for s in seeds) / len(seeds)
        positions += 1
        for name, move in choices.items():
            gains.setdefault(name, []).append(shares[move] - shares[network_move])
            changed[name] = changed.get(name, 0) + (move != network_move)
        if time.time() - last_print > 60:
            last_print = time.time()
            report(gains, changed, positions)
    report(gains, changed, positions)


def report(gains, changed, positions):
    print(f"\nSytuacji: {positions}. Zysk na jedną decyzję względem samej sieci:")
    for name, values in gains.items():
        mean, spread = average(values)
        share = changed[name] / positions
        print(f"  {name}: {mean:+.2f} pkt proc. (±{spread:.2f}), inny ruch w {share:.0%}", flush=True)


if __name__ == "__main__":
    main()
