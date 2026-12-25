"""Bot, który gra wytrenowaną siecią. Liczy w numpy, bez torcha.

Plik .npz zawiera same macierze sieci (robi go export_model). Numpy dla
jednej sytuacji jest dużo szybsze niż torch, a sieć jest ta sama.
"""

import functools

import numpy as np

from wirus.rl.actions import Decision
from wirus.rl.observation import encode


class NumpyNet:
    """Dwie małe sieci: polityka (oceny akcji) i wartość (kto wygrywa)."""

    def __init__(self, path):
        data = np.load(path)
        self.policy = self._read_layers(data, "policy")
        self.value = self._read_layers(data, "value")
        # Ostatnia warstwa ułożona wierszami, po jednym na akcję
        self.last_layer = np.ascontiguousarray(self.policy[-1][0].T)
        # Czy sieć uczyła się z kolorami w stałej kolejności (symmetry.py)
        self.sort_colors = "sort_colors" in data and bool(data["sort_colors"])

    @staticmethod
    def _read_layers(data, name):
        layers = []
        while f"{name}_w{len(layers)}" in data:
            number = len(layers)
            # Transpozycja, żeby liczyć wejście @ macierz, także dla wielu wejść naraz
            weights = np.ascontiguousarray(data[f"{name}_w{number}"].T)
            layers.append((weights, data[f"{name}_b{number}"]))
        return layers

    @staticmethod
    def _run(layers, x):
        for weights, bias in layers[:-1]:
            x = np.maximum(x @ weights + bias, 0.0)  # ReLU
        weights, bias = layers[-1]
        return x @ weights + bias

    def logits(self, observations):
        return self._run(self.policy, observations)

    def option_scores(self, observation, options):
        """To samo co logits(observation)[options], ale ok. 3 razy szybciej.

        Większość wejść to zera, a z 437 wyjść potrzeba kilkunastu, więc
        mnożymy tylko potrzebne wiersze macierzy.
        """
        used = observation.nonzero()[0]
        weights, bias = self.policy[0]
        x = np.maximum(observation[used] @ weights[used] + bias, 0.0)
        for weights, bias in self.policy[1:-1]:
            x = np.maximum(x @ weights + bias, 0.0)
        return self.last_layer[options] @ x + self.policy[-1][1][options]

    def values(self, observations):
        return self._run(self.value, observations)[..., 0]


@functools.lru_cache(maxsize=20)
def load_net(path):
    """Wczytuje sieć. W jednym procesie każda jest w pamięci tylko raz."""
    return NumpyNet(path)


def export_model(model, path, sort_colors=False):
    """Zapisuje sieć z MaskablePPO do pliku .npz."""
    policy = model.policy
    arrays = {}
    parts = {
        "policy": [*policy.mlp_extractor.policy_net, policy.action_net],
        "value": [*policy.mlp_extractor.value_net, policy.value_net],
    }
    for name, modules in parts.items():
        linear = [module for module in modules if hasattr(module, "weight")]
        for number, module in enumerate(linear):
            arrays[f"{name}_w{number}"] = module.weight.detach().cpu().numpy().copy()
            arrays[f"{name}_b{number}"] = module.bias.detach().cpu().numpy().copy()
    np.savez(path, sort_colors=sort_colors, **arrays)


class ModelBot:
    """Domyślnie gra najlepiej ocenianą akcję.

    sample=True losuje akcję zgodnie z prawdopodobieństwami sieci. Tak grają
    starsze wersje w self-play, żeby nie powtarzały w kółko tego samego.
    """

    name = "model"

    def __init__(self, path, rng, sample=False):
        self.net = load_net(str(path))
        self.rng = rng
        self.sample = sample

    def move_probabilities(self, view, moves):
        """Jak chętnie sieć zagrałaby każdy z ruchów. Zwraca słownik ruch -> szansa."""
        result = {}

        def follow(actions, probability):
            decision = Decision(view, moves, self.net.sort_colors)
            for action in actions:
                decision.choose(action)
            if decision.move is not None:
                result[decision.move] = probability
                return
            options = decision.options()
            scores = self.net.option_scores(encode(decision), options)
            weights = np.exp(scores - scores.max())
            for action, share in zip(options, weights / weights.sum()):
                follow([*actions, action], probability * float(share))

        follow([], 1.0)
        return result

    def choose(self, view, moves):
        decision = Decision(view, moves, self.net.sort_colors)
        while decision.move is None:
            options = decision.options()
            if len(options) == 1:
                decision.choose(options[0])
                continue
            scores = self.net.option_scores(encode(decision), options)
            if self.sample:
                weights = np.exp(scores - scores.max())
                action = self.rng.choices(options, weights.tolist())[0]
            else:
                action = options[int(scores.argmax())]
            decision.choose(action)
        return decision.move
