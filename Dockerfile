# Everything the experiments need: LIBERO, MuJoCo and the policies.
# The project's own code is added at launch, so editing it needs no rebuild.
FROM ghcr.io/astral-sh/uv:python3.12-bookworm-slim

RUN apt-get update && apt-get install -y --no-install-recommends \
        build-essential cmake ffmpeg git libegl1 libgl1 libglib2.0-0 libosmesa6 \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app
COPY pyproject.toml uv.lock ./
RUN uv sync --frozen --no-dev --no-install-project
ENV PATH=/app/.venv/bin:$PATH

# Draw on the CPU. Modal's GPUs cannot open a graphics display, and using the
# same renderer everywhere keeps results comparable between machines.
ENV MUJOCO_GL=osmesa PYOPENGL_PLATFORM=osmesa

# Object meshes and textures, about 1 GB.
RUN python -c "from libero.libero import get_assets_path; print(get_assets_path())"
