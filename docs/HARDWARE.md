# Hardware inventory

Measured on 2026-12-05 with `tools/gpu-probe.sh` over the tailnet (Herdr `hc exec`), except where marked **unverified**. Re-run the probe rather than trusting this file after any hardware change.

## Access

The Linux boxes are **shared into** our tailnet from someone else's; direct SSH is refused by their tailnet policy. We reach them through Herdr, which already holds working sessions:

```sh
hc machine ls                     # m2, m4, raspi, omarchy-intel, hermes-m1, cmi-ai, cmi-node-01
hc exec --on cmi-ai 'hostname'    # run a command, print its output, no terminal needed
hc read cmi-ai/t3                 # read an existing terminal's screen
```

`kevin-Precision-7680` is on the tailnet and answers ping but is **not** in Herdr's machine list and rejects our keys — no access until a key is installed there.

## cmi-ai — Dell Precision 5820 Tower (the "96 GB" box)

Role: CPU training and, once the V100s land, the GPU trainer.

| | |
| --- | --- |
| OS | Ubuntu 26.04.1 LTS, kernel 7.0.0-44 |
| CPU | Intel Xeon W-2123, 4 cores / 8 threads @ 3.60 GHz |
| RAM | 91 GiB (2.7 used, 57 buff/cache at probe time) |
| Disk | 915 GB NVMe root, 805 GB free; 916 GB NVMe at `/mnt/cmi-models`, 822 GB free |
| GPU | NVIDIA Quadro K4200, 4 GB, Kepler (GK104) — **no driver loaded, no `/dev/nvidia*`, no `nvcc`** |
| Containers | podman 5.7.0 |
| Python | system 3.14.4, no pip, no uv, no conda |
| Other | git, no ffmpeg |

`/mnt/cmi-models` is owned by another user and holds ~48 GB of Qwen4-35B-A3B GGUF for llama.cpp. It is an inference cache, not training data.

**No CUDA exists here today.** The K4200 cannot run modern CUDA (Kepler, CC 3.0) and has no driver anyway.

## cmi-node-01 — the CUDA box, fully committed to inference

Role: model serving. Not a trainer while the current workload runs.

| | |
| --- | --- |
| OS | Ubuntu 26.04.1 LTS, kernel 7.0.0-44 |
| CPU | Intel Xeon W-2123, 4 cores / 8 threads |
| RAM | 61 GiB total, **53 GiB in use**, 1.5 GiB swap used |
| Disk | 1.8 TB NVMe, 314 GB used, **1.4 TB free** |
| GPU | **2× Quadro P4000, 8 GB each**, CC 6.1 (Pascal), driver 580.196.07 (advertises CUDA 13.0 API) |
| GPU load | ~7.4 GB used on each card by `strata` serving Qwen3.8-Flash-Next (52 GB RSS) |
| Containers | Docker 29.10.0 (socket requires sudo for `tds`) |
| Python | system 3.14.4, no pip/uv/conda, **no torch, no ML packages** |
| Other | ffmpeg |

The CUDA engine is the `...-linux-x86_64-cuda-cuda12` build — everything running is CUDA 12. No CUDA toolkit is installed; only the driver.

## Macs and small boards

| machine | chip | RAM | GPU cores | notes |
| --- | --- | --- | --- | --- |
| MacBook Air M4 (`air`) | M4 | 16 GiB | 8 | no torch; 12 GB free disk |
| Mac mini M4 (`m4`) | M4 | 16 GiB | 10 | no torch; 14 GB free |
| Mac mini M2 Pro (`m2`) | M2 Pro | 32 GiB | 16 | torch 2.6.0 with MPS working; only 12 GB free disk |
| Raspberry Pi 5 (`raspi`) | Cortex-A76 ×4 | 8 GiB | — | no torch; aarch64 |
| `omarchy-intel` | i3-8100B (2018 Mac mini) | 7.6 GiB | UHD 630 | no NVIDIA; tests only |
| Galaxy S20 FE | — | — | — | not a compute target |

## Measured with this repo (2026-12-05)

Both Linux boxes were cloned, given `uv` + Python 3.12, and run against this repo:

| machine | tests | smoke | RoomAEnv step rate |
| --- | --- | --- | --- |
| `cmi-ai` | 13/13 OK | `SMOKE_OK` | **15,238 steps/s** single core |
| `cmi-node-01` | 13/13 OK | `SMOKE_OK` | **15,121 steps/s** single core |

Environment used: `uv venv --python 3.12` + `uv pip install mujoco gymnasium numpy` (~15 s). A full `uv sync` also pulls CPU PyTorch for Stable-Baselines3 and did not complete inside ten minutes on `cmi-ai`.

## What is missing everywhere

- No PyTorch, JAX, CUDA toolkit, conda or uv on either Linux box.
- No ROS, no Gazebo, no Isaac Sim/Lab, no SLAM checkout, no detector training stack.
- No NVIDIA driver on `cmi-ai` at all.
