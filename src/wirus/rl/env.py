"""Środowisko gymnasium: jeden uczący się gracz, reszta to boty.

Nagroda jest tylko za wynik partii: +1 za wygraną, -1 za przegraną, 0 w trakcie.
Nic nie podpowiada strategii.
"""

import random

import gymnasium as gym
import numpy as np

from wirus.bots.arena import make_bot
from wirus.engine.game import Game
from wirus.rl.actions import NUM_ACTIONS, Decision
from wirus.rl.observation import OBSERVATION_SIZE, encode

# Po tylu turach partia jest przerywana (truncated), żeby trening nie utknął.
MAX_TURNS = 400


class WirusEnv(gym.Env):
    metadata = {"render_modes": []}

    def __init__(
        self, opponents=(("random", 1.0),), tables=((2, 1.0),), seed=0, sort_colors=False
    ):  # fmt: skip
        """opponents: pary (nazwa bota, waga losowania).

        tables: pary (liczba graczy, waga losowania). Liczba graczy jest
        losowana przed każdą partią.
        """
        self.sort_colors = sort_colors
        self.observation_space = gym.spaces.Box(0.0, 3.0, (OBSERVATION_SIZE,), np.float32)
        self.action_space = gym.spaces.Discrete(NUM_ACTIONS)
        self.rng = random.Random(f"trening-{seed}")
        self.bot_cache = {}
        self.set_opponents(opponents)
        self.set_tables(tables)

    def set_tables(self, tables):
        """Zmienia liczbę graczy przy stole. Działa od następnej partii."""
        self.table_sizes = [size for size, _ in tables]
        self.table_weights = [weight for _, weight in tables]

    def set_opponents(self, opponents):
        """Zmienia pulę przeciwników. Działa od następnej partii."""
        self.opponent_names = [name for name, _ in opponents]
        self.opponent_weights = [weight for _, weight in opponents]
        # Usunięte z puli modele nie zajmują pamięci.
        self.bot_cache = {n: b for n, b in self.bot_cache.items() if n in self.opponent_names}

    def _random_opponent(self):
        name = self.rng.choices(self.opponent_names, self.opponent_weights)[0]
        if name not in self.bot_cache:
            self.bot_cache[name] = make_bot(name, self.rng)
        return self.bot_cache[name]

    def reset(self, *, seed=None, options=None):
        super().reset(seed=seed)
        if seed is not None:
            self.rng.seed(f"trening-{seed}")
        # Partia, w której przeciwnik wygra przed moim ruchem, niczego nie uczy.
        # Przy pustym stole to niemożliwe, ale pętla kosztuje tyle co nic.
        while True:
            num_players = self.table_sizes[0]
            if len(self.table_sizes) > 1:
                num_players = self.rng.choices(self.table_sizes, self.table_weights)[0]
            self.game = Game(num_players, self.rng)
            self.agent = self.rng.randrange(num_players)
            self.bots = {
                player: self._random_opponent()
                for player in range(num_players)
                if player != self.agent
            }
            self._play_until_agent_decides()
            if self.game.winner is None:
                return encode(self.decision), {}

    def _play_until_agent_decides(self):
        """Gra za przeciwników i wykonuje wymuszone ruchy agenta."""
        game = self.game
        while game.winner is None and game.turns < MAX_TURNS:
            view = game.view(game.current)
            moves = view.legal_moves()
            if game.current == self.agent:
                self.decision = Decision(view, moves, self.sort_colors)
                if self.decision.move is None:
                    return
                move = self.decision.move  # jedyny legalny ruch
            elif len(moves) == 1:
                move = moves[0]
            else:
                move = self.bots[game.current].choose(view, moves)
            game.play(move, check=False)

    def step(self, action):
        self.decision.choose(action)
        if self.decision.move is None:
            # Dalszy krok tego samego ruchu (Przeszczep, Epidemia)
            return encode(self.decision), 0.0, False, False, {}

        self.game.play(self.decision.move, check=False)
        self._play_until_agent_decides()
        winner = self.game.winner
        if winner is not None:
            reward = 1.0 if winner == self.agent else -1.0
            # Partia skończona: obserwacja nie jest już do niczego używana.
            return np.zeros(OBSERVATION_SIZE, np.float32), reward, True, False, {}
        if self.game.turns >= MAX_TURNS:
            self.decision = Decision(self.game.view(self.agent), None, self.sort_colors)
            return encode(self.decision), 0.0, False, True, {}
        return encode(self.decision), 0.0, False, False, {}

    def action_masks(self):
        mask = np.zeros(NUM_ACTIONS, dtype=bool)
        mask[self.decision.options()] = True
        return mask
