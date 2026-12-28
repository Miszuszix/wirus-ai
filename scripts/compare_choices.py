"""Czy sieci grają podobnie: ile razy wybierają ten sam ruch w tej samej sytuacji.

Użycie: uv run python scripts/compare_choices.py MODEL MODEL ... --games 300
Sytuacje pochodzą z partii 1 na 1, które grają losowo dobrane pary tych modeli,
więc żaden styl nie jest uprzywilejowany. Pytamy o zdanie wszystkie modele.
Dla porównania warto dodać dwa kolejne zapisy tej samej sieci.
"""

import argparse
import random

from wirus.bots.arena import MAX_TURNS, make_bot
from wirus.engine.game import Game


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("models", nargs="+")
    parser.add_argument("--games", type=int, default=300)
    parser.add_argument("--seed", type=int, default=9_000_000)
    args = parser.parse_args()

    bots = [make_bot(name, random.Random(0)) for name in args.models]
    count = len(bots)
    same_move = [[0] * count for _ in range(count)]
    same_kind = [[0] * count for _ in range(count)]
    situations = 0
    for seed in range(args.seed, args.seed + args.games):
        rng = random.Random(f"porownanie-{seed}")
        seats = [rng.randrange(count) for _ in range(2)]
        game = Game(2, rng)
        while game.winner is None and game.turns < MAX_TURNS:
            view = game.view(game.current)
            moves = view.legal_moves()
            if len(moves) == 1:
                game.play(moves[0], check=False)
                continue
            choices = [bot.choose(view, moves) for bot in bots]
            situations += 1
            for a in range(count):
                for b in range(count):
                    same_move[a][b] += choices[a] == choices[b]
                    same_kind[a][b] += choices[a].kind == choices[b].kind
            game.play(choices[seats[game.current]], check=False)

    for number, name in enumerate(args.models):
        print(f"{number:3}  {name}")
    for title, table in (("ten sam ruch", same_move), ("ten sam rodzaj ruchu", same_kind)):
        print(f"\n{title} (% sytuacji)")
        print("     " + "".join(f"{n:6}" for n in range(count)))
        for a in range(count):
            print(f"{a:3}  " + "".join(f"{100 * n / situations:6.1f}" for n in table[a]))
    print(f"\nsytuacji: {situations}, partii: {args.games}")


if __name__ == "__main__":
    main()
