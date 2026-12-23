"""The record of one episode, and how it is stored on disk.

Every experiment reads and writes this format:

    <run>/<suite>/<task>/<episode>/
        episode.json   what was run and how it ended
        steps.npz      simulator state, robot state and action at every step
        video.mp4      fixed camera on the left, wrist camera on the right
"""

import json
from dataclasses import asdict, dataclass
from pathlib import Path

import imageio.v3 as imageio
import numpy as np


@dataclass
class Summary:
    policy: str
    suite: str
    task: int
    episode: int  # also selects the starting scene
    command: str
    success: bool
    steps: int


@dataclass
class Episode:
    summary: Summary
    states: np.ndarray  # (steps + 1, ...) full simulator state
    robot: np.ndarray  # (steps + 1, 8) gripper position, orientation and opening
    actions: np.ndarray  # (steps, 7)
    frames: np.ndarray  # (steps + 1, height, 2 * width, 3)

    def save(self, run: Path, frames_per_second: int) -> None:
        folder = run / self.summary.suite / str(self.summary.task) / str(self.summary.episode)
        folder.mkdir(parents=True, exist_ok=True)
        np.savez_compressed(
            folder / "steps.npz", states=self.states, robot=self.robot, actions=self.actions
        )
        imageio.imwrite(folder / "video.mp4", self.frames, fps=frames_per_second, codec="libx264")
        # Written last, so a folder with an episode.json is always complete.
        (folder / "episode.json").write_text(json.dumps(asdict(self.summary), indent=2))


def summaries(run: Path) -> list[Summary]:
    """Every finished episode of a run."""
    return [Summary(**json.loads(path.read_text())) for path in sorted(run.rglob("episode.json"))]
