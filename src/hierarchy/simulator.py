"""Several copies of one LIBERO task at once, each in its own process."""

from functools import partial

import gymnasium as gym
import numpy as np
from gymnasium import spaces
from gymnasium.vector import AsyncVectorEnv, AutoresetMode
from gymnasium.wrappers import TransformObservation

RESOLUTION = 256
FRAMES_PER_SECOND = 20

IMAGE = spaces.Box(0, 255, (RESOLUTION, RESOLUTION, 3), np.uint8)
OBSERVATION = spaces.Dict(
    {
        "observation.images.image": IMAGE,  # fixed camera
        "observation.images.image2": IMAGE,  # wrist camera
        "observation.state": spaces.Box(-np.inf, np.inf, (8,), np.float32),
    }
)


def build(suite: str, task: int, copy: int, copies: int) -> gym.Env:
    # LIBERO loads the CPU renderer, which crashes PyTorch's compiler if it is
    # loaded first. Importing it here means the policy has already been loaded.
    from lerobot.sim.integrations.libero import canonical_observation
    from libero.libero import benchmark

    from hierarchy.libero import Libero

    environment = Libero(
        task_suite=benchmark.get_benchmark_dict()[suite](),
        task_id=task,
        task_suite_name=suite,
        obs_type="pixels_agent_pos",
        observation_height=RESOLUTION,
        observation_width=RESOLUTION,
        control_freq=FRAMES_PER_SECOND,
        episode_index=copy,
        n_envs=copies,
    )
    return TransformObservation(environment, canonical_observation, OBSERVATION)


def launch(suite: str, task: int, copies: int) -> AsyncVectorEnv:
    """Start `copies` simulators of one task.

    LIBERO ships a fixed list of starting scenes per task. The first reset uses
    scenes 0 to copies - 1, the next reset uses the following ones, and so on.
    """
    return AsyncVectorEnv(
        [partial(build, suite, task, copy, copies) for copy in range(copies)],
        autoreset_mode=AutoresetMode.DISABLED,
        context="spawn",
    )
