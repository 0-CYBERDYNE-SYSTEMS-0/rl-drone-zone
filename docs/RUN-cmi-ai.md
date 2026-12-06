# Run it on cmi-ai

CPU-only today; the V100s change the GPU side, not these steps. System Python is 3.14 and has no pip, so let `uv` provide Python 3.12 (the version this project pins).

```sh
# 1. uv (installs to ~/.local/bin; add it to PATH for this shell)
curl -LsSf https://astral.sh/uv/install.sh | sh
export PATH="$HOME/.local/bin:$PATH"

# 2. the repo
git clone https://github.com/0-CYBERDYNE-SYSTEMS-0/rl-drone-zone.git
cd rl-drone-zone/simfarm

# 3. environment (fetches CPython 3.12 + mujoco, gymnasium, SB3/torch)
uv sync

# 4. prove it
uv run python -m unittest discover -s tests -v     # 13 tests
uv run python scripts/smoke_env.py                 # SMOKE_OK same_seed=True moved=True obs_len=10
uv run python -m simfarm.evaluate                  # random / scripted / PPO on held-out seeds
uv run python -m simfarm.train                     # CPU PPO, 8192 steps
```

Measured on this box on 2026-12-05: 13/13 tests, `SMOKE_OK`, **15,238 env steps/s** single core.

Notes for this box:

- `uv sync` installs CPU PyTorch for Stable-Baselines3 and did not finish inside ten minutes here. If you only need the simulator, skip it: `uv venv --python 3.12 && uv pip install mujoco gymnasium numpy` takes about 15 seconds and the tests plus smoke test pass.

- 8 threads total. MuJoCo stepping is single-threaded, so one training run uses one core; parallel sweeps need `nproc`-1 workers at most.
- Put datasets, checkpoints and `uv` caches on the big NVMe (805 GB free on `/`), not in `/mnt/cmi-models`, which belongs to another user.
- `uv sync` pulls CPU PyTorch (~1 GB). If that is unwelcome, `uv sync --no-install-package torch` breaks SB3; instead run the smoke test with `uv run --with mujoco --with gymnasium python scripts/smoke_env.py`.
- After the V100s are installed, do **not** re-resolve the environment with CUDA 13 wheels. Keep the CUDA 12 line: `uv pip install torch --index-url https://download.pytorch.org/whl/cu126` and pin 2.9.x.

## First real measurement to take here

```sh
uv run python - <<'PY'
import time, gymnasium as gym
from simfarm.env import RoomAEnv
env = RoomAEnv(); env.reset(seed=0)
t0 = time.time(); n = 2000
for _ in range(n): env.step([0.0, 0.0])
dt = time.time() - t0
print(f"{n/dt:.0f} env steps/s single core")
PY
```

Record the number in the PR or issue you open. Throughput claims without this measurement are guesses.
