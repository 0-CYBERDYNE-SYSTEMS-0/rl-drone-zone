#!/usr/bin/env bash
# Read-only hardware/software inventory for an RL + vision training host.
# Usage: bash gpu-probe.sh        (or: ssh HOST 'bash -s' < gpu-probe.sh)
set -u

line() { printf '\n== %s ==\n' "$1"; }

line host
hostname; uname -srm; (cat /etc/os-release 2>/dev/null | grep -E '^(PRETTY_NAME|VERSION_ID)=') || sw_vers 2>/dev/null

line cpu
if command -v lscpu >/dev/null 2>&1; then
  lscpu | grep -E '^(Model name|Socket\(s\)|Core\(s\) per socket|Thread\(s\) per core|CPU\(s\)|Architecture):'
else
  sysctl -n machdep.cpu.brand_string 2>/dev/null; sysctl -n hw.ncpu 2>/dev/null
fi

line memory
if command -v free >/dev/null 2>&1; then free -h; else vm_stat 2>/dev/null | head -5; sysctl -n hw.memsize 2>/dev/null; fi

line disks
df -h 2>/dev/null | grep -E '^(Filesystem|/dev/|tmpfs)' | head -12

line gpu
if command -v nvidia-smi >/dev/null 2>&1; then
  nvidia-smi --query-gpu=index,name,memory.total,memory.used,driver_version,compute_cap,pcie.link.gen.max,pcie.link.width.max --format=csv
  nvidia-smi topo -m 2>/dev/null | head -12
  nvidia-smi -q -d ECC,POWER,CLOCK 2>/dev/null | grep -E 'ECC Mode|Power Limit|Max Clocks|Graphics *:|SM *:' | head -12
else
  echo "nvidia-smi: absent"
  (lspci 2>/dev/null | grep -Ei 'vga|3d|display') || (system_profiler SPDisplaysDataType 2>/dev/null | grep -E 'Chipset|Cores|Metal')
fi

line cuda
(command -v nvcc >/dev/null 2>&1 && nvcc --version | tail -2) || echo "nvcc: absent"
ls -d /usr/local/cuda* 2>/dev/null

line containers
for c in docker podman nerdctl; do command -v "$c" >/dev/null 2>&1 && "$c" --version 2>/dev/null; done
(command -v docker >/dev/null 2>&1 && docker info 2>/dev/null | grep -E 'Runtimes|Default Runtime|NVIDIA' ) || true
dpkg -l 2>/dev/null | grep -c nvidia-container-toolkit || true

line python
for p in python3 python; do command -v "$p" >/dev/null 2>&1 && "$p" -c 'import sys;print(sys.executable, sys.version.split()[0])'; done
python3 - <<'PY' 2>/dev/null || true
mods = ["torch","jax","tensorflow","ultralytics","mmcv","mmdet","numpy","cv2","open3d","transformers","diffusers","gymnasium","isaacsim","isaaclab","px4","rclpy"]
import importlib
out = []
for m in mods:
    try:
        mod = importlib.import_module(m)
        out.append(f"{m}={getattr(mod,'__version__','?')}")
    except Exception:
        pass
print(" | ".join(out) or "no relevant python packages importable")
PY
python3 -c 'import torch;print("torch cuda:", torch.version.cuda, "available:", torch.cuda.is_available(), "devices:", torch.cuda.device_count())' 2>/dev/null || true

line tooling
for t in conda mamba micromamba uv pip nvidia-smi dcgmi nvtop git ffmpeg; do printf '%s: %s\n' "$t" "$(command -v "$t" 2>/dev/null || echo absent)"; done
ls -d ~/miniconda3/envs/* ~/anaconda3/envs/* ~/.venvs/* 2>/dev/null | head -20

line stacks
ls -d ~/IsaacLab ~/isaacsim ~/isaac-sim ~/PX4-Autopilot ~/AirSim ~/flightmare ~/gym-pybullet-drones ~/droid-slam ~/DPVO ~/ORB_SLAM3 2>/dev/null || echo "no known sim/SLAM checkouts in \$HOME"
echo "ROS_DISTRO=${ROS_DISTRO:-unset}"

line limits
ulimit -a 2>/dev/null | grep -E 'open files|virtual memory|max memory'
cat /proc/sys/vm/swappiness 2>/dev/null
nproc 2>/dev/null
