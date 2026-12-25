"""Długa próba silnika: losowe partie ze sprawdzaniem niezmienników po każdym ruchu.

Użycie: uv run python scripts/stress_engine.py [liczba_partii] [liczba_graczy]
"""

import multiprocessing
import random
import sys
import time

from wirus.engine.game import Game, check_invariants

PROCESSES = 4
MAX_TURNS = 20_000


def play_games(job):
    """Rozgrywa partie o podanych ziarnach. Zwraca listę długości partii."""
    seeds, num_players = job
    lengths = []
    for seed in seeds:
        rng = random.Random(seed)
        # Co piąta partia z włączonym przełącznikiem "organ u przeciwnika"
        game = Game(num_players, rng, organ_on_opponent=seed % 5 == 0)
        while game.winner is None:
            game.play(rng.choice(game.legal_moves()))
            check_invariants(game)
            assert game.turns < MAX_TURNS, f"partia się nie kończy, ziarno {seed}"
        lengths.append(game.turns)
    return lengths


def main():
    games = int(sys.argv[1]) if len(sys.argv) > 1 else 10_000
    num_players = int(sys.argv[2]) if len(sys.argv) > 2 else 2
    start = time.time()
    jobs = [(range(i, games, PROCESSES), num_players) for i in range(PROCESSES)]
    with multiprocessing.Pool(PROCESSES) as pool:
        lengths = sorted(sum(pool.map(play_games, jobs), []))
    seconds = time.time() - start
    print(f"{len(lengths)} partii, graczy: {num_players}, bez błędów, {seconds:.0f} s")
    print(f"tury: średnio {sum(lengths) / len(lengths):.0f}, najwięcej {lengths[-1]}")


if __name__ == "__main__":
    main()
