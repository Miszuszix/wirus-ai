"""Mecz botów na wiele partii.

Użycie: uv run python -m wirus.cli.match rules random --games 5000
Bot to "random", "rules" albo ścieżka do modelu .npz.
"""

import argparse
import time

from wirus.bots.arena import confidence_interval, play_match


def main():
    parser = argparse.ArgumentParser(description="Mecz botów na wiele partii")
    parser.add_argument("bots", nargs="+", help="random, rules albo plik modelu .npz")
    parser.add_argument("--games", type=int, default=5000)
    parser.add_argument("--seed", type=int, default=1_000_000)
    parser.add_argument("--processes", type=int, default=4)
    args = parser.parse_args()
    if not 2 <= len(args.bots) <= 6:
        parser.error("podaj od 2 do 6 botów")

    start = time.time()
    wins, unfinished = play_match(args.bots, args.games, args.seed, args.processes)
    for name, won in zip(args.bots, wins):
        low, high = confidence_interval(won, args.games)
        print(f"{name}: {won / args.games:.1%} (95%: {low:.1%} - {high:.1%})")
    print(f"partii: {args.games}, nierozstrzygnięte: {unfinished}, {time.time() - start:.0f} s")


if __name__ == "__main__":
    main()
