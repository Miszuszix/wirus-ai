"""Mierzy, ile dają symulacje: model z symulacjami kontra bot bez nich.

Użycie: uv run python scripts/measure_search.py MODEL PRZECIWNIK --minutes 5
Partie idą parami na tym samym ziarnie: raz model siedzi na pierwszym miejscu,
raz na drugim. Wynik jest wypisywany na bieżąco, więc można przerwać w każdej chwili.
"""

import argparse
import random
import time

from wirus.bots.arena import confidence_interval, make_bot, play_game
from wirus.rl.advisor import Advisor, SearchBot


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("model")
    parser.add_argument("opponent", help="random, rules albo plik modelu .npz")
    parser.add_argument("--minutes", type=float, default=5)
    parser.add_argument("--deals", type=int, default=100, help="najwyżej tyle rozdań na decyzję")
    parser.add_argument("--processes", type=int, default=4)
    parser.add_argument("--seed", type=int, default=0)
    args = parser.parse_args()

    wins = games = 0
    start = last_print = time.time()
    with Advisor(args.model, args.processes, seed=args.seed + 1) as advisor:
        search_bot = SearchBot(advisor, seconds=60, max_deals=args.deals)
        opponent = make_bot(args.opponent, random.Random(args.seed))
        while time.time() - start < args.minutes * 60:
            seat = games % 2
            bots = [search_bot, opponent] if seat == 0 else [opponent, search_bot]
            rng = random.Random(f"symulacje-{args.seed}-{games // 2}")
            wins += play_game(bots, rng) == seat
            games += 1
            if time.time() - last_print > 60:
                last_print = time.time()
                report(wins, games, start)
    report(wins, games, start)


def report(wins, games, start):
    low, high = confidence_interval(wins, games)
    seconds = (time.time() - start) / games
    print(
        f"wygrane {wins}/{games} = {wins / games:.1%} (95%: {low:.1%} - {high:.1%}), "
        f"{seconds:.1f} s na partię",
        flush=True,
    )


if __name__ == "__main__":
    main()
