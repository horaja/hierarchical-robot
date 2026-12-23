"""Run a policy on a LIBERO task and record every episode.

python -m hierarchy.evaluate runs/baseline --policy <checkpoint> --suite libero_goal
"""

import argparse
from collections.abc import Iterator
from pathlib import Path

import numpy as np
import torch
from gymnasium.vector import AsyncVectorEnv

from hierarchy import simulator
from hierarchy.episode import Episode, Summary
from hierarchy.policy import Policy


def rollout(policy: Policy, simulators: AsyncVectorEnv) -> Iterator[dict]:
    """Play one episode in every simulator and yield what each one recorded.

    The batch runs until its last episode ends. Steps an episode took after it
    had already succeeded are cut off.
    """
    copies = simulators.num_envs
    commands = list(simulators.get_attr("task_description"))
    limit = simulators.get_attr("_max_episode_steps")[0]

    policy.reset()
    observation, info = simulators.reset(seed=0)
    observations, states, actions = [observation], [info["state"]], []
    length = np.full(copies, limit)
    success = np.zeros(copies, dtype=bool)

    for step in range(1, limit + 1):
        action = policy.act(observation, commands)
        observation, _, _, _, info = simulators.step(action)
        observations.append(observation)
        states.append(info["state"])
        actions.append(action)

        length[info["is_success"] & ~success] = step
        success |= info["is_success"]
        if success.all():
            break

    for i, steps in enumerate(length):
        kept = observations[: steps + 1]
        yield {
            "command": commands[i],
            "success": bool(success[i]),
            "steps": int(steps),
            "states": np.stack([state[i] for state in states[: steps + 1]]),
            "robot": np.stack([o["observation.state"][i] for o in kept]),
            "actions": np.stack([action[i] for action in actions[:steps]]),
            "frames": np.stack(
                [
                    np.hstack([o["observation.images.image"][i], o["observation.images.image2"][i]])
                    for o in kept
                ]
            ),
        }


def evaluate(
    run: Path, checkpoint: str, suite: str, tasks: list[int], episodes: int, copies: int
) -> None:
    """Record `episodes` episodes of each task, skipping tasks that are already done."""
    torch.manual_seed(0)
    policy = None
    for task in tasks:
        if len(list((run / suite / str(task)).glob("*/episode.json"))) >= episodes:
            continue
        policy = policy or Policy(checkpoint)
        simulators = simulator.launch(suite, task, min(copies, episodes))
        try:
            episode = 0
            while episode < episodes:
                for record in rollout(policy, simulators):
                    facts = {key: record.pop(key) for key in ("command", "success", "steps")}
                    summary = Summary(checkpoint, suite, task, episode, **facts)
                    if episode < episodes:
                        Episode(summary, **record).save(run, simulator.FRAMES_PER_SECOND)
                    episode += 1
        finally:
            simulators.close()


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("run", type=Path, help="folder to save the episodes in")
    parser.add_argument("--policy", required=True, help="LeRobot checkpoint")
    parser.add_argument("--suite", required=True, help="for example libero_goal")
    parser.add_argument("--tasks", type=int, nargs="+", default=range(10), help="default: 0 to 9")
    parser.add_argument("--episodes", type=int, default=10, help="per task")
    parser.add_argument("--copies", type=int, default=10, help="simulators to run at once")
    options = parser.parse_args()

    evaluate(
        options.run,
        options.policy,
        options.suite,
        options.tasks,
        options.episodes,
        options.copies,
    )


if __name__ == "__main__":
    main()
