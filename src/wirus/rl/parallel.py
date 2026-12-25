"""Wiele środowisk rozłożonych na kilka procesów.

Każdy proces prowadzi swoją grupę partii. Za jednym razem dostaje akcje dla
całej grupy, a odsyła obserwacje, nagrody i maski. Gotowy SubprocVecEnv
z stable-baselines3 ma osobny proces na każde środowisko i osobno pyta
o maski, co przy tak szybkiej grze zajmuje więcej czasu niż sama gra.
"""

import multiprocessing
import signal

import numpy as np
from stable_baselines3.common.vec_env.base_vec_env import VecEnv

from wirus.rl.env import WirusEnv


def _worker(pipe, parent_pipes, seeds, settings):
    # Kopie rur głównego programu trzeba zamknąć. Inaczej po jego nagłym
    # zakończeniu recv() czekałoby w nieskończoność, a proces by został.
    for parent_pipe in parent_pipes:
        parent_pipe.close()
    signal.signal(signal.SIGINT, signal.SIG_IGN)  # Ctrl+C obsługuje train.py
    envs = [WirusEnv(seed=seed, **settings) for seed in seeds]
    while True:
        try:
            command, data = pipe.recv()
        except EOFError:
            return
        if command == "reset":
            observations = np.stack([env.reset()[0] for env in envs])
            pipe.send((observations, np.stack([env.action_masks() for env in envs])))
        elif command == "step":
            pipe.send(_step_all(envs, data))
        elif command == "set_opponents":
            for env in envs:
                env.set_opponents(data)
            pipe.send(None)
        elif command == "set_tables":
            for env in envs:
                env.set_tables(data)
            pipe.send(None)
        elif command == "close":
            return


def _step_all(envs, actions):
    observations, rewards, dones, masks = [], [], [], []
    truncated_ends = {}  # ostatnia obserwacja partii przerwanych limitem tur
    for index, (env, action) in enumerate(zip(envs, actions)):
        observation, reward, terminated, truncated, _ = env.step(int(action))
        if terminated or truncated:
            if truncated:
                truncated_ends[index] = observation
            observation, _ = env.reset()
        observations.append(observation)
        rewards.append(reward)
        dones.append(terminated or truncated)
        masks.append(env.action_masks())
    return np.stack(observations), rewards, dones, np.stack(masks), truncated_ends


class ParallelWirusEnv(VecEnv):
    """Zestaw środowisk w formie, której oczekuje stable-baselines3."""

    def __init__(self, num_envs, processes, first_seed, **settings):
        sample = WirusEnv(**settings)
        super().__init__(num_envs, sample.observation_space, sample.action_space)
        # fork: procesy powstają przed siecią, nie importują od nowa torcha
        # i dzielą z głównym programem pamięć (mamy tylko 7 GB).
        context = multiprocessing.get_context("fork")
        self.groups = np.array_split(np.arange(num_envs), processes)
        self.pipes = []
        self.workers = []
        for group in self.groups:
            ours, theirs = context.Pipe()
            seeds = [first_seed + int(index) for index in group]
            args = (theirs, [*self.pipes, ours], seeds, settings)
            worker = context.Process(target=_worker, args=args, daemon=True)
            worker.start()
            theirs.close()
            self.pipes.append(ours)
            self.workers.append(worker)

    def reset(self):
        for pipe in self.pipes:
            pipe.send(("reset", None))
        results = [pipe.recv() for pipe in self.pipes]
        self.masks = np.concatenate([masks for _, masks in results])
        return np.concatenate([observations for observations, _ in results])

    def step_async(self, actions):
        for pipe, group in zip(self.pipes, self.groups):
            pipe.send(("step", actions[group]))

    def step_wait(self):
        results = [pipe.recv() for pipe in self.pipes]
        observations = np.concatenate([r[0] for r in results])
        rewards = np.array(sum((r[1] for r in results), []), dtype=np.float32)
        dones = np.array(sum((r[2] for r in results), []), dtype=bool)
        self.masks = np.concatenate([r[3] for r in results])
        infos = [{} for _ in range(self.num_envs)]
        for group, result in zip(self.groups, results):
            for index, observation in result[4].items():
                # sb3 używa tego do oszacowania reszty przerwanej partii
                infos[group[index]] = {
                    "TimeLimit.truncated": True,
                    "terminal_observation": observation,
                }
        return observations, rewards, dones, infos

    def set_opponents(self, opponents):
        self._send_to_all("set_opponents", opponents)

    def set_tables(self, tables):
        self._send_to_all("set_tables", tables)

    def _send_to_all(self, command, data):
        for pipe in self.pipes:
            pipe.send((command, data))
        for pipe in self.pipes:
            pipe.recv()

    def close(self):
        for pipe in self.pipes:
            pipe.send(("close", None))
        for worker in self.workers:
            worker.join(timeout=5)

    # Reszta to metody, których wymaga klasa VecEnv. Potrzebne są tylko maski.

    def env_method(self, method_name, *args, indices=None, **kwargs):
        if method_name != "action_masks":
            raise NotImplementedError(method_name)
        return list(self.masks)

    def get_attr(self, attr_name, indices=None):
        if attr_name == "action_masks":
            return [None] * self.num_envs  # wystarczy, że atrybut "istnieje"
        if attr_name == "render_mode":
            return [None] * self.num_envs
        raise AttributeError(attr_name)

    def set_attr(self, attr_name, value, indices=None):
        raise NotImplementedError(attr_name)

    def env_is_wrapped(self, wrapper_class, indices=None):
        return [False] * self.num_envs
