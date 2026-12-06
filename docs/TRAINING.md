# What can be trained, and where

Written against the hardware measured in [`HARDWARE.md`](HARDWARE.md). Numbers in the "needs" column are planning figures, not benchmarks; measure before promising.

Naming used here, from the project's own shorthand: **nano-core** (the agent/decision model in `/home/tds/apps/nano-core`), **DINO** (DINOv2/v3 visual backbones), **YOLO** (detector family, including NanoDet-class tiny detectors), **SLAM** (visual SLAM: ORB-SLAM3 for the classical path, DROID-SLAM/DPVO for learned).

## By model

| model | what "training" actually means | needs | verdict |
| --- | --- | --- | --- |
| YOLO / NanoDet | supervised fine-tune on labelled frames | 8–16 GB VRAM at 640 px, hours | **fits a single P4000; comfortable on a V100** |
| DINOv2/v3 ViT-S/B | frozen features + head (minutes), LoRA (hours), full FT (hours–day) | 12–24 GB VRAM at 224 px | fits a V100; P4000 only at small batch |
| DINOv2 ViT-L | LoRA or full fine-tune | 32 GB+ with checkpointing | only if the V100s are the 32 GB variant |
| learned SLAM (DPVO / DROID) | fine-tune on synthetic sequences | 12–24 GB at reduced resolution; from-scratch needs far more | fine-tune yes on V100; from scratch no |
| ORB-SLAM3 | not trained — calibrated and tuned | CPU, stereo/mono intrinsics | CPU on any box |
| vision policy (RL) | PPO/SAC over rendered observations | GPU sim throughput, or cached frames | no GPU sim available (see below) |
| nano-core decision model | classifier/router from logged turns | CPU, minutes | any box, unchanged by GPUs |

## The simulator problem

Isaac Sim/Isaac Lab need RT cores — an RTX 4080 is the stated minimum — so **neither the P4000s nor V100s can run them**. The GPU-parallel drone sims are therefore out, and the options are:

- **MuJoCo MJX / Brax** — JAX on `jax[cuda12]`, which still targets sm_70. Vectorised physics on the V100s, no photoreal rendering.
- **MuJoCo CPU** (what `simfarm` does now) — 8 threads on either Linux box, one core per env; fine for Gate A, not for thousands of envs.
- **MuJoCo EGL rendering on the GPU** — offscreen camera frames without RT cores, then a vision policy trained on cached observations.
- **Warp** — CUDA-native, works on Volta; a bigger lift.

## Where each machine lands

- **Today, nothing needs a GPU.** The prototype is CPU-only and runs on `cmi-ai`, both Macs, and (memory permitting) `cmi-node-01`.
- **`cmi-node-01`** trains nothing until the `strata` model server stops; it is using ~14.6 of 16 GB VRAM.
- **`cmi-ai` now** = CPU sim, data prep, and hosting. **After the V100s** = the trainer for detectors, DINO, and learned SLAM fine-tunes.
- **Macs** = development, tests, and small MPS experiments on the M2 Pro; not a training target.

## Order of work that wastes the least time

1. Measure CPU steps/s for `RoomAEnv` on `cmi-ai` (see `RUN-cmi-ai.md`).
2. Bring up the V100s and record matmul TFLOPS and images/s for a 640 px detector fine-tune.
3. Only then choose between the perception track (detector → DINO features → learned SLAM) and the policy track (MJX vectorised PPO). Doing both at once on this hardware is how neither finishes.
