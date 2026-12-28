"""Turniej 1 na 1 każdy z każdym. Służy do wyboru najlepszej sieci.

Użycie: uv run python scripts/tournament.py MODEL MODEL ... --games 2000
Wiersz pokazuje, ile partii (w %) dany bot wygrał z botem z kolumny.
Zwycięzcę turnieju trzeba potem ocenić na innych ziarnach: najlepszy wynik
z wielu jest zwykle trochę zawyżony szczęściem.
"""

import argparse
import itertools
import time

from wirus.bots.arena import play_batch, run_jobs


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("bots", nargs="+", help="random, rules albo pliki modeli .npz")
    parser.add_argument("--games", type=int, default=2000, help="partii na parę")
    parser.add_argument("--seed", type=int, default=2_000_000)
    parser.add_argument("--processes", type=int, default=4)
    args = parser.parse_args()

    start = time.time()
    seeds = range(args.seed, args.seed + args.games)
    pairs = list(itertools.combinations(range(len(args.bots)), 2))
    # Każda para podzielona na kawałki, żeby wszystkie procesy miały co robić.
    parts = args.processes
    keys = [(pair, part) for pair in pairs for part in range(parts)]
    jobs = [([args.bots[a], args.bots[b]], seeds[part::parts]) for (a, b), part in keys]
    share = {}
    for ((a, b), _), (wins, _) in zip(keys, run_jobs(play_batch, jobs, args.processes)):
        share[a, b] = share.get((a, b), 0) + wins[0] / args.games
        share[b, a] = share.get((b, a), 0) + wins[1] / args.games

    for number, name in enumerate(args.bots):
        print(f"{number:3}  {name}")
    print("\n     " + "".join(f"{n:6}" for n in range(len(args.bots))) + "  średnia")
    for a in range(len(args.bots)):
        row = [share.get((a, b)) for b in range(len(args.bots))]
        cells = "".join("     -" if s is None else f"{100 * s:6.1f}" for s in row)
        average = sum(s for s in row if s is not None) / (len(row) - 1)
        print(f"{a:3}  {cells}  {100 * average:6.1f}")
    print(f"\npartii na parę: {args.games}, {time.time() - start:.0f} s")


if __name__ == "__main__":
    main()
