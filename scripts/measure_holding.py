"""Sprawdzian: jak model gra, gdy przeciwnik trzyma Błąd lekarski na ręce.

Przeciwnik dostaje tę kartę na początku i zagrywa ją tylko wtedy, gdy od razu
wygrywa. Takiej okazji 1 na 1 nie ma nigdy (przeciwnik z 4 zdrowymi organami
już by wygrał), więc w praktyce trzyma ją do końca i gra dwiema kartami. Tak
zrobił człowiek w partii z 2026-12-28. To wyłącznie pomiar:
takiego przeciwnika nie wolno dawać do treningu (CLAUDE.md, "Cel dalszego rozwoju").

Użycie: uv run python scripts/measure_holding.py MODEL PRZECIWNIK --games 10000
"""

import argparse
import random

from wirus.bots.arena import MAX_TURNS, confidence_interval, make_bot, run_jobs
from wirus.engine.body import has_won
from wirus.engine.cards import MEDICAL_ERROR
from wirus.engine.effects import apply_to_bodies, copy_bodies
from wirus.engine.game import Game


class HoldingBot:
    """Gra jak podany bot, ale Błąd lekarski trzyma do wygrywającego ruchu."""

    def __init__(self, bot):
        self.bot = bot

    def choose(self, view, moves):
        allowed = []
        for move in moves:
            if MEDICAL_ERROR in move.cards:
                bodies = copy_bodies(view.bodies)
                apply_to_bodies(bodies, view.player, move)
                if has_won(bodies[view.player]):
                    return move
            else:
                allowed.append(move)
        return self.bot.choose(view, allowed)


def deal_error_to(game, player):
    """Zamienia miejscami Błąd lekarski z pierwszą kartą na ręce gracza."""
    for cards in [game.deck, *game.hands]:
        if MEDICAL_ERROR in cards:
            place = cards.index(MEDICAL_ERROR)
            cards[place], game.hands[player][0] = game.hands[player][0], cards[place]
            break
    for hand in game.hands:
        hand.sort()


def play_part(job):
    model, opponent, seeds = job
    rng = random.Random(f"boty-{seeds[0]}")
    bots = [make_bot(model, rng), HoldingBot(make_bot(opponent, rng))]
    wins = 0
    for seed in seeds:
        game = Game(2, random.Random(f"trzyma-{seed}"))
        deal_error_to(game, 1)
        while game.winner is None and game.turns < MAX_TURNS:
            view = game.view(game.current)
            moves = view.legal_moves()
            game.play(bots[game.current].choose(view, moves), check=False)
        wins += game.winner == 0
    return wins


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("model")
    parser.add_argument("opponent", help="random, rules albo plik modelu .npz")
    parser.add_argument("--games", type=int, default=10_000)
    parser.add_argument("--seed", type=int, default=7_000_000)
    parser.add_argument("--processes", type=int, default=4)
    args = parser.parse_args()
    seeds = range(args.seed, args.seed + args.games)
    jobs = [
        (args.model, args.opponent, seeds[i :: args.processes]) for i in range(args.processes)
    ]
    wins = sum(run_jobs(play_part, jobs, args.processes))
    low, high = confidence_interval(wins, args.games)
    print(
        f"{args.model} kontra {args.opponent} trzymający Błąd: "
        f"{wins / args.games:.1%} (95%: {low:.1%} - {high:.1%}), partii: {args.games}"
    )


if __name__ == "__main__":
    main()
