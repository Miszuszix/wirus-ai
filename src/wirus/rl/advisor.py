"""Ocena ruchów symulacjami: szansa wygranej i statystyki każdego ruchu.

Dla każdego legalnego ruchu rozgrywamy wiele partii do końca. Karty, których
gracz nie widzi, są za każdym razem losowane od nowa, a dalej wszyscy grają
siecią. Szansa wygranej to po prostu odsetek wygranych symulacji.

Każde rozdanie sprawdzamy ze wszystkimi ruchami naraz. Porównanie jest wtedy
uczciwsze, bo żaden ruch nie dostaje lepszych kart niż inne.

Wynik symulacji ma błąd, a ruchy często różnią się o 1-2 pkt proc. Ruch
z najwyższym wynikiem bywa więc tylko szczęśliwcem. Dlatego wśród ruchów,
których symulacje nie potrafią rozróżnić, polecamy ten, który woli sieć.
Jeśli sieć żadnego z nich naprawdę nie poleca, zostaje najwyższy wynik.
"""

import multiprocessing
import random
import signal
import time
from dataclasses import dataclass

from wirus.bots.arena import confidence_interval
from wirus.engine.body import healthy_count
from wirus.engine.game import sample_game
from wirus.rl.model_bot import ModelBot

MAX_TURNS = 400  # dłuższa symulacja liczy się jako niewygrana
ROUNDS_AHEAD = 3  # po ilu kolejkach liczymy zdrowe organy
NETWORK_SAYS_YES = 0.10  # od ilu (0-1) uznajemy, że sieć naprawdę poleca ruch
MIN_DEALS = 60  # tyle rozdań dostaje każdy ruch, zanim cokolwiek odrzucimy


@dataclass
class MoveStats:
    """Zebrane wyniki symulacji jednego ruchu."""

    move: tuple
    games: int = 0
    wins: int = 0
    my_healthy: int = 0  # suma moich zdrowych organów po kilku kolejkach
    best_other_healthy: int = 0  # to samo dla najlepszego przeciwnika
    network: float = 0.0  # jak chętnie zagrałaby ten ruch sama sieć (0-1)
    spoiled: int = 0  # ile razy do mojej następnej tury ubyło mi zdrowych organów

    def add(self, result):
        won, mine, other, spoiled = result
        self.games += 1
        self.wins += won
        self.my_healthy += mine
        self.best_other_healthy += other
        self.spoiled += spoiled

    @property
    def win_share(self):
        return self.wins / max(1, self.games)

    @property
    def interval(self):
        return confidence_interval(self.wins, self.games)


def clearly_worse(stat, best):
    """Czy różnica wygranych jest większa niż przypadkowy błąd symulacji (95%)."""
    error = 0.0
    for s in (stat, best):
        # +1 i +2 chronią przed zerowym błędem, gdy wynik to 0% albo 100%
        share = (s.wins + 1) / (s.games + 2)
        error += share * (1 - share) / (s.games + 2)
    return best.win_share - stat.win_share > 1.96 * error**0.5


def rank(stats, alive):
    """Kolejność na liście: ruch polecany, potem reszta według wygranych.

    Ruchy odrzucone w trakcie liczenia mają mniej partii, więc idą na koniec.
    """
    top = max(alive, key=lambda s: s.win_share)
    similar = [s for s in alive if not clearly_worse(s, top)]
    # Sieć rozstrzyga tylko wtedy, gdy coś poleca. Porównywanie np. 0,07%
    # z 0,0001% to szum, a jej ulubiony ruch mógł już odpaść w symulacjach.
    liked = [s for s in similar if s.network >= NETWORK_SAYS_YES]
    recommended = max(liked, key=lambda s: (s.network, s.win_share)) if liked else top
    dropped = [s for s in stats if s not in alive]
    others = [s for s in alive if s is not recommended]
    others.sort(key=lambda s: s.win_share, reverse=True)
    dropped.sort(key=lambda s: s.win_share, reverse=True)
    return [recommended, *others, *dropped]


def simulate(view, move, bot, seed):
    """Jedna symulacja od zagrania ruchu do końca partii."""
    me = view.player
    game = sample_game(view, random.Random(seed))
    game.play(move, check=False)
    n = game.num_players
    healthy_after_move = healthy_count(game.bodies[me])
    spoiled = None
    organs = None  # (moje, najlepszego przeciwnika) po ROUNDS_AHEAD kolejkach

    while game.winner is None and game.turns < MAX_TURNS:
        if game.turns == n:  # wszyscy inni już zagrali, znowu moja tura
            spoiled = healthy_count(game.bodies[me]) < healthy_after_move
        if game.turns == ROUNDS_AHEAD * n:
            organs = _organ_counts(game, me)
        current = game.view(game.current)
        moves = current.legal_moves()
        game.play(moves[0] if len(moves) == 1 else bot.choose(current, moves), check=False)

    # Partia mogła skończyć się wcześniej, wtedy liczy się stan końcowy.
    if spoiled is None:
        spoiled = healthy_count(game.bodies[me]) < healthy_after_move
    if organs is None:
        organs = _organ_counts(game, me)
    return game.winner == me, organs[0], organs[1], spoiled


def _organ_counts(game, me):
    others = [healthy_count(body) for i, body in enumerate(game.bodies) if i != me]
    return healthy_count(game.bodies[me]), max(others)


_worker_bot = None  # sieć wczytana raz w każdym procesie


def _start_worker(model_path):
    global _worker_bot
    # Ctrl+C obsługuje główny program, procesy liczące mają je zignorować.
    signal.signal(signal.SIGINT, signal.SIG_IGN)
    _worker_bot = ModelBot(model_path, random.Random(0))


def _run_deals(job):
    view, moves, seeds = job
    return [[simulate(view, move, _worker_bot, seed) for seed in seeds] for move in moves]


class Advisor:
    """Trzyma sieć i procesy, które liczą symulacje."""

    def __init__(self, model_path, processes=6, seed=0):
        self.processes = processes
        self.next_seed = seed * 1_000_000_000
        self.bot = ModelBot(model_path, random.Random(seed))
        self.pool = None
        if processes > 1:
            context = multiprocessing.get_context("spawn")
            self.pool = context.Pool(processes, _start_worker, (str(model_path),))

    def close(self):
        if self.pool is not None:
            self.pool.terminate()
            self.pool.join()
            self.pool = None

    def __enter__(self):
        return self

    def __exit__(self, *_):
        self.close()

    def evaluate(self, view, seconds=5.0, max_deals=20_000, moves=None, max_games=None):
        """Ocenia ruchy. Zwraca listę MoveStats, na początku ruch polecany."""
        deadline = time.time() + seconds
        moves = view.legal_moves() if moves is None else moves
        stats = [MoveStats(move) for move in moves]
        if isinstance(self.bot, ModelBot) and len(moves) > 1:
            likes = self.bot.move_probabilities(view, moves)
            for stat in stats:
                stat.network = likes[stat.move]
        alive = list(stats)
        deals = 0
        per_job = 5  # rozdań w jednym zadaniu, dalej dopasowane do szybkości
        while deals < max_deals:
            started = time.time()
            self._run_round(view, alive, per_job)
            deals += per_job * self.processes
            now = time.time()
            # Następna runda ma trwać ok. 0,4 s, żeby nie przekroczyć czasu.
            alive = self._drop_hopeless(alive) if deals >= MIN_DEALS else alive
            work_left = deadline - now
            if work_left <= 0 or len(alive) == 1:
                break
            if max_games is not None:
                left = max_games - sum(s.games for s in stats)
                if left < len(alive) * self.processes:
                    break
            speed = per_job / max(0.001, now - started)
            per_job = max(2, min(200, int(speed * min(0.4, work_left))))
            if max_games is not None:
                per_job = max(1, min(per_job, left // (len(alive) * self.processes)))
        return rank(stats, alive)

    def _run_round(self, view, alive, per_job):
        moves = [s.move for s in alive]
        jobs = []
        for _ in range(self.processes):
            jobs.append((view, moves, range(self.next_seed, self.next_seed + per_job)))
            self.next_seed += per_job
        if self.pool is None:
            batches = [
                [[simulate(view, move, self.bot, seed) for seed in seeds] for move in moves]
                for view, moves, seeds in jobs
            ]
        else:
            batches = self.pool.map(_run_deals, jobs)
        for batch in batches:
            for stat, results in zip(alive, batch):
                for result in results:
                    stat.add(result)

    @staticmethod
    def _drop_hopeless(alive):
        """Porzuca ruchy wyraźnie gorsze od najlepszego, żeby nie marnować czasu."""
        best = max(alive, key=lambda s: s.win_share)
        return [s for s in alive if s is best or s.interval[1] >= best.interval[0]]


class SearchBot:
    """Bot, który przed ruchem robi symulacje. Silniejszy od samej sieci, ale wolny."""

    name = "model z symulacjami"

    def __init__(self, advisor, seconds=1.0, max_deals=20_000):
        self.advisor = advisor
        self.seconds = seconds
        self.max_deals = max_deals

    def choose(self, view, moves):
        return self.advisor.evaluate(view, self.seconds, self.max_deals, moves)[0].move
