"""Ile wart jest nawyk sieci: ta sama sieć z nawykiem i bez niego (etap 10).

Jedna strona gra zwykłą siecią, druga tą samą siecią, której zabraniamy jednego
rodzaju ruchów. Jeśli po zakazie wygrywa mniej niż 50%, nawyk pomaga.
To wyłącznie pomiar gotowej sieci. Zakazy nie trafiają do treningu ani doradcy
(CLAUDE.md, "Cel dalszego rozwoju").

Użycie: uv run python scripts/habit_value.py MODEL --games 10000
"""

import argparse
import random

from wirus.bots.arena import MAX_TURNS, confidence_interval, make_bot, run_jobs
from wirus.engine.body import VACCINATED, organ_state
from wirus.engine.game import Game
from wirus.engine.moves import DISCARD, PLAY_ERROR, PLAY_ORGAN, PLAY_VACCINE, PLAY_VIRUS

ME = 0


def no_discard_instead_of_organ(move, moves, bodies):
    """Gdy da się położyć organ, nie wolno odrzucać."""
    return move.kind == DISCARD and any(option.kind == PLAY_ORGAN for option in moves)


def always_organ(move, moves, bodies):
    """Gdy da się położyć organ, wolno tylko to."""
    return move.kind != PLAY_ORGAN and any(option.kind == PLAY_ORGAN for option in moves)


def never_error(move, moves, bodies):
    return move.kind == PLAY_ERROR


def no_vaccine_for_opponent(move, moves, bodies):
    return move.kind == PLAY_VACCINE and move.targets[0][0] != ME


def no_virus_on_own(move, moves, bodies):
    return move.kind == PLAY_VIRUS and move.targets[0][0] == ME


def always_immunize(move, moves, bodies):
    """Rada z instrukcji: jak najszybciej uodparniaj. Gdy się da, wolno tylko to."""

    def immunizes(option):
        if option.kind != PLAY_VACCINE or option.targets[0][0] != ME:
            return False
        return organ_state(bodies[ME][option.targets[0][1]]) == VACCINATED

    return not immunizes(move) and any(immunizes(option) for option in moves)


HABITS = {
    "nie odrzuca, gdy może położyć organ": no_discard_instead_of_organ,
    "zawsze kładzie organ, gdy może": always_organ,
    "nigdy nie zagrywa Błędu": never_error,
    "nie szczepi cudzych organów": no_vaccine_for_opponent,
    "nie zaraża swoich organów": no_virus_on_own,
    "zawsze uodparnia, gdy może": always_immunize,
}


def play_part(job):
    model, habit, seeds = job
    forbidden = HABITS[habit]
    rng = random.Random(f"boty-{seeds[0]}")
    bots = [make_bot(model, rng), make_bot(model, rng)]
    wins = 0
    for seed in seeds:
        game = Game(2, random.Random(f"nawyk-{seed}"))
        while game.winner is None and game.turns < MAX_TURNS:
            view = game.view(game.current)
            moves = view.legal_moves()
            if game.current == ME:
                # Odrzucić kartę można zawsze, więc coś zostaje na liście.
                moves = [move for move in moves if not forbidden(move, moves, view.bodies)]
            move = moves[0] if len(moves) == 1 else bots[game.current].choose(view, moves)
            game.play(move, check=False)
        wins += game.winner == ME
    return wins


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("models", nargs="+")
    parser.add_argument("--games", type=int, default=10_000)
    parser.add_argument("--only", choices=HABITS, help="zmierz tylko ten nawyk")
    parser.add_argument("--seed", type=int, default=8_800_000)
    parser.add_argument("--processes", type=int, default=4)
    args = parser.parse_args()
    seeds = range(args.seed, args.seed + args.games)
    parts = args.processes
    habits = [args.only] if args.only else list(HABITS)
    for model in args.models:
        print(f"\n{model}, partii na wiersz: {args.games}")
        jobs = [(model, habit, seeds[p::parts]) for habit in habits for p in range(parts)]
        results = run_jobs(play_part, jobs, args.processes)
        for number, habit in enumerate(habits):
            wins = sum(results[number * parts : (number + 1) * parts])
            low, high = confidence_interval(wins, args.games)
            print(f"  {habit:38} {wins / args.games:.1%} ({low:.1%} - {high:.1%})", flush=True)


if __name__ == "__main__":
    main()
