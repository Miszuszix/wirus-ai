"""W jakich sytuacjach sieć robi to, co robi: materiał do opisu strategii (etap 10).

play_style.py liczy, jak często pada dany ruch. Ten skrypt sprawdza okoliczności,
np. czy sieć rzadziej kładzie organy, gdy trzyma na ręce Błąd lekarski.
Sieć gra 1 na 1 ze swoją kopią, liczymy ruchy tylko jednej strony.

Użycie: uv run python scripts/strategy_facts.py MODEL MODEL ... --games 5000
"""

import argparse
import random
from collections import Counter

from wirus.bots.arena import MAX_TURNS, make_bot, run_jobs
from wirus.engine.body import IMMUNE, INFECTED, STERILE, VACCINATED, healthy_count, organ_state
from wirus.engine.cards import MEDICAL_ERROR, THIEF, WILD, organ_card
from wirus.engine.game import Game
from wirus.engine.moves import (
    DISCARD, DRAW, PLAY_ERROR, PLAY_ORGAN, PLAY_THIEF, PLAY_VACCINE, PLAY_VIRUS,
)  # fmt: skip

ME, OTHER = 0, 1
STATE_NAMES = {
    STERILE: "sterylny", INFECTED: "zarażony", VACCINATED: "zaszczepiony", IMMUNE: "uodporniony",
}  # fmt: skip


def yes_no(value):
    return "tak" if value else "nie"


def can_immunize(move, mine):
    """Czy ten ruch to druga szczepionka na mój organ."""
    if move.kind != PLAY_VACCINE or move.targets[0][0] != ME:
        return False
    return organ_state(mine[move.targets[0][1]]) == VACCINATED


def note_decision(stats, view, moves, move, turn):
    """Dopisuje do stats okoliczności jednego ruchu. Pary: (co, w jakiej sytuacji)."""
    mine, theirs = view.bodies[ME], view.bodies[OTHER]
    holds_error = MEDICAL_ERROR in view.hand
    my_healthy, their_healthy = healthy_count(mine), healthy_count(theirs)

    def rate(name, happened):
        stats["razy", name] += 1
        stats["tak", name] += happened

    kinds = {option.kind for option in moves}
    if PLAY_ORGAN in kinds:
        placed = move.kind == PLAY_ORGAN
        rate(f"kładzie organ | trzyma Błąd: {yes_no(holds_error)}", placed)
        rate(f"kładzie organ | ma zdrowych: {my_healthy}", placed)
        rate(f"kładzie organ | przeciwnik ma zdrowych: {their_healthy}", placed)
        if turn == 1:
            rate("kładzie organ | pierwsza tura", placed)
    if any(can_immunize(option, mine) for option in moves):
        rate("uodparnia swój organ, gdy może", can_immunize(move, mine))
    if organ_card(WILD) in view.hand and mine[WILD] is None:
        placed = move.kind == PLAY_ORGAN and move.cards == (organ_card(WILD),)
        rate(f"kładzie organ wielokolorowy | ma zdrowych: {my_healthy}", placed)
    if move.kind == DISCARD:
        for size in (1, 2, 3):
            rate(f"odrzucając, wyrzuca kart: {size}", len(move.cards) == size)
    if PLAY_ERROR in kinds:
        advantage = their_healthy - my_healthy
        label = "4 lub więcej" if advantage >= 4 else str(max(advantage, 0))
        rate(f"zagrywa Błąd | przeciwnik ma zdrowych więcej o: {label}", move.kind == PLAY_ERROR)
    if move.kind in (PLAY_VIRUS, PLAY_VACCINE):
        player, color = move.targets[0]
        state = STATE_NAMES[organ_state(view.bodies[player][color])]
        whose = "swój" if player == ME else "cudzy"
        what = "wirus" if move.kind == PLAY_VIRUS else "szczepionka"
        for name in STATE_NAMES.values():
            if name != "uodporniony":
                rate(f"{what} na {whose}, organ był: {name}", state == name)
        if (what, whose) in (("wirus", "swój"), ("szczepionka", "cudzy")):
            # Dziwne ruchy: pomagają przeciwnikowi albo szkodzą sobie.
            rate(f"{what} na {whose} | trzyma Błąd", holds_error)
            rate(f"{what} na {whose} | trzyma Złodzieja", THIEF in view.hand)
    if move.kind == PLAY_THIEF:
        player, color = move.targets[0]
        for name in STATE_NAMES.values():
            if name != "uodporniony":
                state = STATE_NAMES[organ_state(view.bodies[player][color])]
                rate(f"kradnie organ: {name}", state == name)


def play_part(job):
    model, seeds = job
    rng = random.Random(f"boty-{seeds[0]}")
    bots = [make_bot(model, rng), make_bot(model, rng)]
    stats = Counter()
    for seed in seeds:
        game = Game(2, random.Random(f"fakty-{seed}"))
        turn = 0
        had_error = played_error = empty_swap = helped_before_swap = helped = False
        while game.winner is None and game.turns < MAX_TURNS:
            player = game.current
            view = game.view(player)
            moves = view.legal_moves()
            move = moves[0] if len(moves) == 1 else bots[player].choose(view, moves)
            if player == ME and move.kind != DRAW:
                turn += 1
                had_error = had_error or MEDICAL_ERROR in view.hand
                if len(moves) > 1:
                    note_decision(stats, view, moves, move, turn)
                if move.kind == PLAY_VACCINE and move.targets[0][0] == OTHER:
                    helped = True
                if move.kind == PLAY_ERROR:
                    played_error = True
                    empty_swap = all(lying is None for lying in view.bodies[ME])
                    helped_before_swap = helped
            game.play(move, check=False)
        won = game.winner == ME
        if had_error:
            stats["razy", "wygrywa | miał Błąd i go zagrał: " + yes_no(played_error)] += 1
            stats["tak", "wygrywa | miał Błąd i go zagrał: " + yes_no(played_error)] += won
        else:
            stats["razy", "wygrywa | nie miał Błędu"] += 1
            stats["tak", "wygrywa | nie miał Błędu"] += won
        if played_error:
            stats["razy", "Błąd zagrany z pustym ciałem"] += 1
            stats["tak", "Błąd zagrany z pustym ciałem"] += empty_swap
            stats["razy", "przed Błędem szczepił cudzy organ"] += 1
            stats["tak", "przed Błędem szczepił cudzy organ"] += helped_before_swap
    return stats


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("models", nargs="+")
    parser.add_argument("--games", type=int, default=5000)
    parser.add_argument("--seed", type=int, default=8_500_000)
    parser.add_argument("--processes", type=int, default=4)
    args = parser.parse_args()
    seeds = range(args.seed, args.seed + args.games)
    parts = args.processes
    jobs = [(model, seeds[part::parts]) for model in args.models for part in range(parts)]
    results = run_jobs(play_part, jobs, args.processes)
    columns = []
    for number, model in enumerate(args.models):
        columns.append(sum(results[number * parts : (number + 1) * parts], Counter()))
        print(f"kolumna {number + 1}: {model}")
    print(f"partii na model: {args.games}, w nawiasie liczba sytuacji\n")
    names = sorted({name for stats in columns for what, name in stats if what == "razy"})
    for name in names:
        cells = []
        for stats in columns:
            times = stats["razy", name]
            share = f"{100 * stats['tak', name] / times:.1f}%" if times else "-"
            cells.append(f"{share} ({times})")
        print(f"{name:56}" + "".join(f"{cell:>17}" for cell in cells))


if __name__ == "__main__":
    main()
