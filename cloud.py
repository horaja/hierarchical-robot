"""Run evaluations on Modal, one container per task.

uv run modal run cloud.py::evaluate --run baseline --policy <checkpoint> --suite libero_goal
uv run modal run cloud.py::report --run baseline
uv run modal volume get hierarchical-robot runs/baseline
"""

from pathlib import Path

import modal

app = modal.App("hierarchical-robot")
image = (
    modal.Image.from_dockerfile("Dockerfile")
    .env({"HF_HOME": "/data/models"})
    .add_local_python_source("hierarchy")
)
data = modal.Volume.from_name("hierarchical-robot", create_if_missing=True)


@app.function(
    image=image,
    gpu="A10",
    cpu=12,
    memory=32 * 1024,
    volumes={"/data": data},
    secrets=[modal.Secret.from_name("huggingface-secret")],
    timeout=4 * 60 * 60,
)
def record(run: str, policy: str, suite: str, task: int, episodes: int) -> None:
    from hierarchy.evaluate import evaluate

    evaluate(Path("/data/runs") / run, policy, suite, [task], episodes, copies=10)


@app.function(image=image, volumes={"/data": data})
def summarize(run: str) -> str:
    from hierarchy.report import report

    return report(Path("/data/runs") / run)


@app.local_entrypoint()
def evaluate(
    run: str, policy: str, suite: str, tasks: str = "0,1,2,3,4,5,6,7,8,9", episodes: int = 10
):
    jobs = [(run, policy, suite, int(task), episodes) for task in tasks.split(",")]
    list(record.starmap(jobs))
    print(summarize.remote(run))


@app.local_entrypoint()
def report(run: str):
    print(summarize.remote(run))
