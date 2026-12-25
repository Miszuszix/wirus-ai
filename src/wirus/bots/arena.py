"""Rozgrywanie wielu partii między botami i liczenie odsetka wygranych."""

import math
import multiprocessing
import random
from concurrent.futures import ProcessPoolExecutor

from wirus.bots.simple import RandomBot, RuleBot
from wirus.engine.game import Game

# Partia dłuższa niż tyle tur jest przerywana i nie ma zwycięzcy.
MAX_TURNS = 2000


def make_bot(name, rng):
    """Tworzy bota z nazwy: "random", "rules" albo ścieżka do modelu .npz.

    Dopisek "sample:" przed ścieżką daje model, który losuje akcje zgodnie
    z prawdopodobieństwami sieci (używane w self-play).
    """
    if name == "random":
        return RandomBot(rng)
    if name == "rules":
        return RuleBot(rng)
    # Import dopiero tutaj, żeby proste boty nie potrzebowały numpy.
    from wirus.rl.model_bot import ModelBot

    if name.startswith("sample:"):
        return ModelBot(name.removeprefix("sample:"), rng, sample=True)
    return ModelBot(name, rng)


def play_game(bots, rng, max_turns=MAX_TURNS, on_move=None):
    """Jedna partia. Zwraca numer zwycięzcy albo None po przekroczeniu limitu.

    on_move(game, player, move) jest wołane przed każdym ruchem (do podglądu).
    """
    game = Game(len(bots), rng)
    while game.winner is None and game.turns < max_turns:
        player = game.current
        view = game.view(player)
        moves = view.legal_moves()
        move = moves[0] if len(moves) == 1 else bots[player].choose(view, moves)
        if on_move is not None:
            on_move(game, player, move)
        game.play(move, check=False)
    return game.winner


def play_batch(job):
    """Partie o podanych ziarnach w jednym procesie. job: (nazwy botów, ziarna)."""
    names, seeds = job
    wins = [0] * len(names)
    unfinished = 0
    bot_rng = random.Random(f"boty-{seeds[0]}")
    bots = [make_bot(name, bot_rng) for name in names]
    for seed in seeds:
        winner = play_game(bots, random.Random(f"ocena-{seed}"))
        if winner is None:
            unfinished += 1
        else:
            wins[winner] += 1
    return wins, unfinished


def run_jobs(function, jobs, processes):
    """Wykonuje zadania na kilku procesach, wyniki w kolejności zadań.

    multiprocessing.Pool czeka w nieskończoność, gdy proces padnie. Tutaj
    dostajemy wtedy od razu błąd BrokenProcessPool.
    """
    context = multiprocessing.get_context("spawn")
    with ProcessPoolExecutor(processes, mp_context=context) as pool:
        return list(pool.map(function, jobs))


def play_match(names, games, seed=0, processes=4):
    """Wiele partii na kilku procesach. Zwraca (wygrane każdego, nierozstrzygnięte).

    Gracz zaczynający jest losowany w każdej partii przez silnik.
    """
    parts = max(1, min(processes, games))
    jobs = [(names, range(seed + i, seed + games, parts)) for i in range(parts)]
    if parts == 1:
        results = [play_batch(jobs[0])]
    else:
        results = run_jobs(play_batch, jobs, parts)
    wins = [sum(result[0][i] for result in results) for i in range(len(names))]
    return wins, sum(result[1] for result in results)


def confidence_interval(wins, games):
    """95% przedział ufności odsetka wygranych (wzór Wilsona)."""
    if games == 0:
        return 0.0, 1.0
    z = 1.96
    share = wins / games
    middle = share + z * z / (2 * games)
    spread = z * math.sqrt(share * (1 - share) / games + z * z / (4 * games * games))
    scale = 1 + z * z / games
    return (middle - spread) / scale, (middle + spread) / scale
