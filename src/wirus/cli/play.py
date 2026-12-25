"""Gra z botem w terminalu.

Użycie: uv run python -m wirus.cli.play
Przydatne opcje:
    --players 4          Ty i trzy boty (od 2 do 6 graczy)
    --bot rules          gra z botem regułowym zamiast z modelem
    --think 2            bot przed ruchem liczy symulacje przez 2 sekundy (mocniejszy)
    --seed 5             powtarzalne rozdanie
W trakcie gry: numer ruchu, "p" (podpowiedź z symulacji) albo "q" (koniec).
"""

import argparse
import random

from wirus.bots.arena import make_bot
from wirus.cli.common import Quit, ask_number, default_model, require_model
from wirus.cli.text import (
    STATS_LEGEND, body_text, hand_text, move_text, public_move_text, stats_table,
)  # fmt: skip
from wirus.engine.game import Game

HUMAN = 0


def show_table(game, names):
    print(f"\n--- Tura {game.turns + 1}, w talii {len(game.deck)} kart ---")
    for player, body in enumerate(game.bodies):
        cards = "" if len(game.hands[player]) == 3 else f" [kart na ręce: {len(game.hands[player])}]"
        print(f"  {names[player]}{cards}: {body_text(body)}")


def ask_move(game, names, get_advisor):
    """Pokazuje legalne ruchy i pyta o numer. "p" pokazuje podpowiedź."""
    view = game.view(HUMAN)
    moves = view.legal_moves()
    print(f"  Twoja ręka: {hand_text(view.hand)}")
    for number, move in enumerate(moves, start=1):
        print(f"  {number:>3}. {move_text(move, names)}")
    if len(moves) == 1:
        print("  (jedyny możliwy ruch)")
        return moves[0]
    while True:
        answer = ask_number(f"Ruch 1-{len(moves)} (p = podpowiedź): ", 1, len(moves), extra=("p",))
        if answer != "p":
            return moves[answer - 1]
        advisor = get_advisor()
        if advisor is None:
            print("  Podpowiedzi wymagają pliku modelu, a go nie ma.")
            continue
        print("  Liczę symulacje...")
        stats = advisor.evaluate(view, seconds=4)
        print("  Najlepsze ruchy według symulacji (numer z listy ruchów na końcu):")
        print(stats_table(stats, names, limit=5))
        print("  Numery na liście: " + ", ".join(str(moves.index(s.move) + 1) for s in stats[:5]))
        print(STATS_LEGEND)


def play_one_game(bot, names, rng, get_advisor):
    """Jedna partia. Wszyscy oprócz człowieka grają tym samym botem."""
    game = Game(len(names), rng)
    print(f"\nZaczyna {names[game.current]}.")
    while game.winner is None:
        player = game.current
        if player == HUMAN:
            show_table(game, names)
            move = ask_move(game, names, get_advisor)
        else:
            view = game.view(player)
            moves = view.legal_moves()
            move = moves[0] if len(moves) == 1 else bot.choose(view, moves)
            print(f"\n  >> {names[player]}: {public_move_text(move, names)}")
        game.play(move)
    show_table(game, names)
    print("\nWygrywasz!" if game.winner == HUMAN else f"\nWygrywa {names[game.winner]}.")


def main():
    parser = argparse.ArgumentParser(description="Gra z botami w terminalu")
    parser.add_argument("--players", type=int, default=2, choices=range(2, 7), help="ilu graczy")
    parser.add_argument("--bot", default="model", help="model, rules, random albo plik .npz")
    parser.add_argument("--model", help="plik modelu .npz (domyślnie wg liczby graczy)")
    parser.add_argument("--think", type=float, default=0, help="sekundy symulacji na ruch bota")
    parser.add_argument("--seed", type=int, default=None)
    args = parser.parse_args()
    args.model = args.model or default_model(args.players)

    if args.think > 0 and args.bot != "model":
        parser.error("--think działa tylko z modelem, nie łącz go z --bot")
    if args.bot not in ("model", "rules", "random"):
        require_model(args.bot)

    rng = random.Random(args.seed)
    advisors = []

    def get_advisor():
        """Silnik symulacji uruchamiamy dopiero, gdy jest potrzebny."""
        from pathlib import Path

        from wirus.rl.advisor import Advisor

        if not advisors:
            if not Path(args.model).is_file():
                return None
            advisors.append(Advisor(args.model))
        return advisors[0]

    try:
        if args.think > 0:
            from wirus.rl.advisor import SearchBot

            require_model(args.model)
            bot = SearchBot(get_advisor(), args.think)
        else:
            path = require_model(args.model) if args.bot == "model" else args.bot
            bot = make_bot(path, random.Random(rng.random()))
        names = ["Ty", "Bot"]
        if args.players > 2:
            names = ["Ty"] + [f"Bot {number}" for number in range(1, args.players)]
        print(f"Wirus!, graczy: {args.players}. Wygrywa pierwszy z 4 zdrowymi organami. q kończy grę.")
        while True:
            play_one_game(bot, names, rng, get_advisor)
            if ask_number("Jeszcze jedna partia? 1 = tak, 0 = nie: ", 0, 1) == 0:
                break
    except Quit:
        print("\nKoniec gry.")
    except KeyboardInterrupt:
        print("\nPrzerwane.")
    finally:
        for advisor in advisors:
            advisor.close()


if __name__ == "__main__":
    main()
