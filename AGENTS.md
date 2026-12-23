# Working in this repository

For people and for AI assistants.

## Code

- Name things with plain words. No numbered prefixes, no strings of underscores, no abbreviations a new reader would have to look up.
- Keep it small enough to read. Someone on the project should be able to explain any line, so prefer a short function over a clever one, and a dependency we already have over a new one.
- `src/hierarchy` is code that several experiments share. Code that only one experiment uses stays in that experiment's folder, and moves here once a second one needs it.
- Only `cloud.py` knows about Modal. Everything under `src` must run with plain `python`.
- Do not commit smoke tests, scratch scripts or one-off checks. Check your work, then clean up after yourself, on Modal too.

## Experiments

- Each experiment is one folder in `experiments/`, named after what it studies, with a short README: the question, what we expect, how to run it, and what happened, with dates.
- Experiments do not import from each other. They share episodes, in the format described in `src/hierarchy/episode.py`.
- Look at the videos before the numbers.
- Say how many episodes a number comes from.

## Running

- `uv sync` sets up the project. LIBERO only runs on Linux, so simulation happens on Modal.
- Before a long run, estimate its cost and say so.
- Give every run its own name. Runs are shared on the `hierarchical-robot` volume, so never write into someone else's.

## Git

- Work on a branch and open a pull request. Changes to `src/hierarchy` get a second reader, because every experiment depends on them.
- This repository is public. Keep out credentials, private notes, meeting content and unpublished results.
