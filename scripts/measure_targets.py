"""Kogo atakuje model przy stole, gdzie wszyscy grają nim samym.

Atak to wirus na cudzy organ, Złodziej albo Błąd lekarski. Liczymy, o ile
miejsc dalej siedzi cel: 1 to następny gracz. Losowe wybieranie dałoby równy
podział.

Użycie: uv run python scripts/measure_targets.py MODEL ... [--players 6] [--games 400]
"""

import argparse
import random
from collections import Counter

from wirus.bots.arena import make_bot, play_game, run_jobs
from wirus.engine import moves as m


def count_attacks(job):
    name, players, seeds = job
    distances = Counter()

    def on_move(game, player, move):
        if move.kind in (m.PLAY_VIRUS, m.PLAY_THIEF, m.PLAY_ERROR):
            target = move.targets[0]
            victim = target[0]
            if victim != player:
                distances[(victim - player) % players] += 1

    bots = [make_bot(name, random.Random(0)) for _ in range(players)]
    for seed in seeds:
        play_game(bots, random.Random(f"cele-{seed}"), on_move=on_move)
    return name, distances


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("models", nargs="+")
    parser.add_argument("--players", type=int, default=6)
    parser.add_argument("--games", type=int, default=400)
    parser.add_argument("--processes", type=int, default=5)
    args = parser.parse_args()
    jobs = []
    for name in args.models:
        for first in range(0, args.games, 50):
            jobs.append((name, args.players, range(first, min(first + 50, args.games))))
    totals = {name: Counter() for name in args.models}
    for name, distances in run_jobs(count_attacks, jobs, args.processes):
        totals[name] += distances
    for name, distances in totals.items():
        attacks = sum(distances.values())
        shares = [f"{d} dalej {distances[d] / attacks:.0%}" for d in range(1, args.players)]
        print(f"{name}: ataków {attacks}: " + ", ".join(shares))


if __name__ == "__main__":
    main()
