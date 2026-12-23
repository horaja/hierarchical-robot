# Hierarchical robot

Experiments on robot policies with two levels: a planner that reasons about the task, and a vision-language-action model that controls the robot. Simulation uses [LIBERO](https://libero-project.github.io), and policies are loaded through [LeRobot](https://github.com/huggingface/lerobot).

## Setup

You need [uv](https://docs.astral.sh/uv/) and access to the Modal workspace.

```bash
uv sync
uv run modal setup
```

## Run a policy

This records 10 episodes of every task in a suite, one Modal container per task, then prints the success rates:

```bash
uv run modal run --detach cloud.py::evaluate --run baseline --policy lerobot/pi05_libero_finetuned_v044 --suite libero_goal
```

Tasks that are already finished are skipped, so an interrupted run can be started again with the same command. To see the results again, or download the videos:

```bash
uv run modal run cloud.py::report --run baseline
uv run modal volume get hierarchical-robot runs/baseline
```

Modal cannot use its GPUs for rendering, so LIBERO is drawn on the CPU and the GPU only runs the policy. [AGENTS.md](AGENTS.md#modal) has the details, along with speeds, costs and known problems.

On a Linux machine with a GPU, the same evaluation runs without Modal:

```bash
uv run python -m hierarchy.evaluate runs/baseline --policy lerobot/pi05_libero_finetuned_v044 --suite libero_goal
```

## Layout

| Path | What it is |
|---|---|
| `src/hierarchy/libero.py` | One LIBERO task that also reports the simulator state |
| `src/hierarchy/simulator.py` | Several copies of a task at once |
| `src/hierarchy/policy.py` | Any LeRobot policy: images and a command in, actions out |
| `src/hierarchy/evaluate.py` | Runs a policy and records every episode |
| `src/hierarchy/episode.py` | What is recorded, and how it is stored |
| `src/hierarchy/report.py` | Success rates of a run |
| `cloud.py` | Runs evaluations on Modal |
| `Dockerfile` | The environment everything runs in |
| `experiments/` | One folder per question, added as each one starts |

[AGENTS.md](AGENTS.md) describes how we work in this repository and what we know about running on Modal.
