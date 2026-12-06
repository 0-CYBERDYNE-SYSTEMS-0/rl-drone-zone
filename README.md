# RL Drone Zone / simfarm

A drone autonomy training playground. The long-term target is a repeatable loop — **capture → geometry → physics → learned behaviour → one command** — with a real drone as the agent.

What exists today is the first proving ground: `simfarm/`, a MuJoCo + Gymnasium + Stable-Baselines3 prototype where a planar box with eight rangefinders learns to cross a room. It is deliberately **not** the drone gate; it exists so the contract, tests and pass commands are real before the vehicle changes.

- `SPEC.md` — what is in scope, the gates (A–D), and what is explicitly parked.
- `SIMFARM_RESEARCH_HANDOFF.md` — the research record behind the stack choices.
- `STACKS_TO_RESEARCH.md` — candidate simulators and what to read before the next pass.
- `docs/` — machine inventory, per-machine setup, and what training is possible on the hardware we actually have.
- `tools/` — read-only probes: `gpu-probe.sh` (hardware inventory) and `v100-bringup.sh` (V100 pair verification).

## Quick start

```sh
curl -LsSf https://astral.sh/uv/install.sh | sh      # once, if uv is missing
git clone https://github.com/0-CYBERDYNE-SYSTEMS-0/rl-drone-zone.git
cd rl-drone-zone/simfarm
uv sync                                               # Python 3.12 + mujoco, gymnasium, SB3
uv run python -m unittest discover -s tests -v         # 13 tests, no GPU needed
uv run python scripts/smoke_env.py                     # SMOKE_OK ...
uv run python -m simfarm.evaluate                      # random vs scripted vs PPO
uv run python -m simfarm.train                         # CPU PPO, 8192 steps, saves runs/
```

Everything above runs on CPU and takes seconds to a couple of minutes. No CUDA, no display, no simulator GUI.

## Hardware reality (measured, 2026-12-05)

| machine | GPU | RAM | runs the prototype today? |
| --- | --- | --- | --- |
| `cmi-ai` (Dell Precision 5820) | Quadro K4200 4 GB, **no driver** | 91 GiB | **yes — CPU**, best throughput of the Linux boxes |
| `cmi-node-01` | 2× Quadro P4000 8 GB, **~96% used by an inference server** | 61 GiB (53 in use) | yes, CPU only, memory-tight |
| MacBook Air M4 / Mac mini M4 | 8/10-core GPU, 16 GiB | 16 GiB | yes — CPU, and MPS for later work |
| Mac mini M2 Pro | 16-core GPU, 32 GiB, torch 2.6 + MPS | 32 GiB | yes — the fastest of the Macs |
| Raspberry Pi 5 | none | 8 GiB | tests only, not training |
| `kevin-Precision-7680` | unverified | unverified | no access yet (key not installed) |

Two V100s are due to land in `cmi-ai`; see `docs/V100-BRINGUP.md` for the physical and software checklist, including the constraints that do not go away (no RT cores → no Isaac Sim/Lab; CUDA 13 dropped Volta → driver 580 + CUDA 12).

Details and provenance: [`docs/HARDWARE.md`](docs/HARDWARE.md).

## Status

Prototype verified on this repo: 13 unit tests green, `SMOKE_OK same_seed=True moved=True obs_len=10` on CPython 3.12.14, and the same on both Linux boxes via a clone (2026-12-05):

- `cmi-ai` — 15,238 env steps/s single core
- `cmi-node-01` — 15,121 env steps/s single core

The drone gate has not started. Nothing here trains perception models yet; `docs/TRAINING.md` records what each class of model (detector, DINOv2/v3, learned SLAM, vision policy) actually needs and which machine can supply it.

## Licence

Not declared yet. Treat as all rights reserved until a licence is added.
