"""Podgląd partii botów ruch po ruchu.

Użycie: uv run python -m wirus.cli.watch rules random --seed 1
Z opcją --step program czeka na Enter po każdym ruchu.
"""

import argparse
import random

from wirus.bots.arena import make_bot, play_game
from wirus.cli.text import body_text, hand_text, move_text


def show_game(bot_names, seed, step=False):
    names = [f"Gracz {i + 1} ({name})" for i, name in enumerate(bot_names)]
    bots = [make_bot(name, random.Random(f"{seed}-{i}")) for i, name in enumerate(bot_names)]
    last_game = []  # zapamiętujemy partię, żeby pokazać stół po ostatnim ruchu

    def show_table(game):
        for name, body in zip(names, game.bodies):
            print(f"    {name}: {body_text(body)}")

    def on_move(game, player, move):
        last_game[:] = [game]
        print(f"\nTura {game.turns + 1}, talia {len(game.deck)}, stos {len(game.discard)}")
        show_table(game)
        print(f"  {names[player]} ma: {hand_text(game.hands[player])}")
        print(f"  >> {move_text(move, names)}")
        if step:
            input("  [Enter] ")

    winner = play_game(bots, random.Random(seed), on_move=on_move)
    print("\nKoniec partii:")
    show_table(last_game[0])
    print("Wygrywa " + names[winner] if winner is not None else "Limit tur, bez zwycięzcy")


def main():
    parser = argparse.ArgumentParser(description="Podgląd partii botów")
    parser.add_argument("bots", nargs="+", help="random, rules albo plik modelu .npz")
    parser.add_argument("--seed", type=int, default=1)
    parser.add_argument("--games", type=int, default=1, help="ile partii pokazać po kolei")
    parser.add_argument("--step", action="store_true", help="czekaj na Enter po każdym ruchu")
    args = parser.parse_args()
    if not 2 <= len(args.bots) <= 6:
        parser.error("podaj od 2 do 6 botów")
    for number in range(args.games):
        print(f"\n===== Partia {number + 1}, ziarno {args.seed + number} =====")
        try:
            show_game(args.bots, args.seed + number, args.step)
        except (KeyboardInterrupt, EOFError):
            print("\nPrzerwano.")
            return


if __name__ == "__main__":
    main()
