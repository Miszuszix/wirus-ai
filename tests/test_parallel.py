"""Równoległe środowiska muszą dawać to samo co zwykłe, liczone po kolei."""

import numpy as np

from wirus.rl.env import WirusEnv
from wirus.rl.parallel import ParallelWirusEnv


def test_parallel_equals_sequential():
    settings = {
        "opponents": (("rules", 1.0),),
        "tables": ((2, 1.0), (4, 1.0)),
        "sort_colors": True,
    }
    parallel = ParallelWirusEnv(5, 2, first_seed=100, **settings)
    single = [WirusEnv(seed=100 + i, **settings) for i in range(5)]
    rng = np.random.default_rng(0)
    try:
        observations = parallel.reset()
        assert np.array_equal(observations, np.stack([env.reset()[0] for env in single]))
        finished = 0
        for _ in range(150):
            masks = np.stack(parallel.env_method("action_masks"))
            assert np.array_equal(masks, np.stack([env.action_masks() for env in single]))
            actions = np.array([rng.choice(np.flatnonzero(mask)) for mask in masks])
            observations, rewards, dones, _ = parallel.step(actions)
            for i, env in enumerate(single):
                obs, reward, terminated, truncated, _ = env.step(actions[i])
                assert reward == rewards[i]
                assert dones[i] == (terminated or truncated)
                if dones[i]:
                    obs, _ = env.reset()
                    finished += 1
                assert np.array_equal(obs, observations[i])
        assert finished > 10
    finally:
        parallel.close()
