"""Ocena modeli przy stołach 2-6 osób, reszta miejsc to boty jednego rodzaju.

Użycie: uv run python scripts/evaluate_tables.py models/a.npz models/b.npz
            [--against rules random] [--games 5000] [--sizes 2 3 4 5 6] [--seed 7000000]

--against przyjmuje też plik .npz, wtedy reszta stołu gra tym modelem.
Wszystkie mecze idą przez jedną pulę procesów, żeby żaden rdzeń nie czekał.
"""

import argparse
import multiprocessing
import time

from wirus.bots.arena import confidence_interval, play_batch

CHUNK = 250  # partii w jednym zadaniu


def run_job(job):
    key, names, seeds = job
    wins, unfinished = play_batch((names, seeds))
    return key, wins[0], unfinished


def main():
    parser = argparse.ArgumentParser(description="Ocena modeli przy stołach 2-6 osób")
    parser.add_argument("models", nargs="+")
    parser.add_argument("--against", nargs="+", default=["rules", "random"])
    parser.add_argument("--sizes", nargs="+", type=int, default=[2, 3, 4, 5, 6])
    parser.add_argument("--games", type=int, default=5000)
    parser.add_argument("--seed", type=int, default=7_000_000)
    parser.add_argument("--processes", type=int, default=5)
    args = parser.parse_args()

    jobs = []
    for size in reversed(args.sizes):  # najdłuższe partie na początek
        for model in args.models:
            for bot in args.against:
                names = [model] + [bot] * (size - 1)
                for first in range(args.seed, args.seed + args.games, CHUNK):
                    seeds = range(first, min(first + CHUNK, args.seed + args.games))
                    jobs.append(((bot, size, model), names, seeds))

    start = time.time()
    totals = {}
    unfinished = 0
    with multiprocessing.get_context("spawn").Pool(args.processes) as pool:
        for key, wins, not_finished in pool.imap_unordered(run_job, jobs):
            totals[key] = totals.get(key, 0) + wins
            unfinished += not_finished

    for bot in args.against:
        print(f"\nReszta stołu: {bot}")
        for size in args.sizes:
            for model in args.models:
                won = totals[(bot, size, model)]
                low, high = confidence_interval(won, args.games)
                above = "powyżej" if low > 1 / size else "NIE powyżej"
                print(
                    f"  {size} graczy, {model}: {won / args.games:.1%} "
                    f"(95%: {low:.1%} - {high:.1%}), {above} równej gry {1 / size:.1%}"
                )
    print(f"\npartii na mecz: {args.games}, nierozstrzygnięte: {unfinished}, "
          f"{time.time() - start:.0f} s")  # fmt: skip


if __name__ == "__main__":
    main()
