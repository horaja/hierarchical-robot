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
- Before starting a run on Modal, say what it is for and what it should cost, and get a go-ahead. That includes test runs.
- Give every run its own name. Runs are shared on the `hierarchical-robot` volume, so never write into someone else's.

## Modal

What we know from trying it, measured on 2026-12-22 unless it says otherwise.

### Rendering

- **Images are drawn on the CPU.** The GPU only runs the policy.
- Modal's containers come without NVIDIA's graphics libraries, so `MUJOCO_GL=egl` quietly falls back to a CPU renderer (`llvmpipe`) instead of failing.
- Installing the libraries that match the driver version is not enough. EGL then lists the GPU (seen on L4, A10 and T4), but opening it fails with `EGL_BAD_ACCESS` (tried on L4).
- [Modal's documentation](https://modal.com/docs/guide/gpu#graphics-processing-and-profiling) says graphics is off by default, and to contact support about it on an Enterprise plan.
- We set `MUJOCO_GL=osmesa` in the `Dockerfile` so that every machine draws the same way. Published LIBERO results usually come from GPU rendering, so expect small differences.

### Speed

- One simulator takes about 0.33 s per step with two 256 x 256 cameras. Running 20 at once on 24 cores is about as fast per step as 5 on 12 cores, so add simulators along with cores.
- Simulators take 45 to 60 s to start. Loading π0.5 from the volume takes 2 to 3 minutes.
- π0.5 uses about 11 GB of GPU memory for a batch of 10. Its first chunk of actions took 3.1 s on an L4 and 2.0 s on an A10.
- A container as set up in `cloud.py` (A10, 12 cores, 32 GB) costs about $1.80 an hour at December 2026 prices.

### Things that will catch you out

- **Import order.** The CPU renderer and PyTorch's Triton each bring their own LLVM. Loading LIBERO before the policy crashes with a segmentation fault (exit code 139), which is why `simulator.py` imports LIBERO inside a function.
- **Settings stored in checkpoints.** `lerobot/pi05_libero_finetuned_v044` compiles itself for many minutes at startup and plays 50 actions before looking at the cameras again. `policy.py` turns compiling off and uses 10 actions, as LeRobot's reference results do.
- **Crashes are retried.** Modal restarted a crashing container 8 times before giving up, and each attempt costs money.
- **Logs disappear.** The Starter plan keeps them for one day and allows 10 GPUs at once. Anything worth keeping belongs on the volume.

### Where things are

- Everything is in the `main` environment. The `hierarchical-robot` volume holds `models/` (downloaded checkpoints) and `runs/` (episodes).
- Checkpoints are downloaded with the `huggingface-secret` secret.
- `uv run modal billing report --for today` shows what has been spent.

## Git

- Work on a branch and open a pull request. Changes to `src/hierarchy` get a second reader, because every experiment depends on them.
- This repository is public. Keep out credentials, private notes, meeting content and unpublished results.
