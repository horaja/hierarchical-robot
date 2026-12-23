"""Print the success rate of every task in a run.

python -m hierarchy.report runs/baseline
"""

import sys
from itertools import groupby
from math import sqrt
from pathlib import Path

from hierarchy.episode import Summary, summaries


def interval(successes: int, total: int) -> tuple[float, float]:
    """95% Wilson interval of a success rate, in percent."""
    z = 1.96
    rate = successes / total
    center = (rate + z**2 / (2 * total)) / (1 + z**2 / total)
    spread = z * sqrt(rate * (1 - rate) / total + z**2 / (4 * total**2)) / (1 + z**2 / total)
    return 100 * (center - spread), 100 * (center + spread)


def row(name: str, group: list[Summary]) -> str:
    successes, total = sum(e.success for e in group), len(group)
    low, high = interval(successes, total)
    score = f"{100 * successes / total:5.1f}%  ({successes}/{total}, {low:.0f} to {high:.0f})"
    return f"{score:32}{name}"


def report(run: Path) -> str:
    lines = []
    episodes = sorted(summaries(run), key=lambda e: (e.suite, e.task, e.episode))
    for suite, in_suite in groupby(episodes, key=lambda e: e.suite):
        in_suite = list(in_suite)
        lines += ["", row(suite, in_suite)]
        for task, in_task in groupby(in_suite, key=lambda e: e.task):
            in_task = list(in_task)
            lines.append(row(f"  {task}  {in_task[0].command}", in_task))
    return "\n".join(lines).strip() or f"No finished episodes in {run}"


if __name__ == "__main__":
    print(report(Path(sys.argv[1])))
