#!/usr/bin/env bash
# Read-only bring-up check for a V100 pair. Safe to run before/after driver install.
set -u
echo "== cards on the bus =="
lspci -nn | grep -i -E 'v100|tesla|3d controller|vga' || echo "no NVIDIA display/compute device found"

echo "== driver =="
if command -v nvidia-smi >/dev/null 2>&1; then
  nvidia-smi --query-gpu=index,name,memory.total,driver_version,compute_cap,pcie.link.gen.current,pcie.link.width.current --format=csv
  echo "-- BAR1 (must be >= VRAM or Above-4G is off) --"
  nvidia-smi -q 2>/dev/null | grep -E 'BAR1 Total|Total *:' | head -6
  echo "-- ECC / power --"
  nvidia-smi --query-gpu=ecc.mode.current,power.limit,power.max_limit,clocks.max.sm --format=csv
else
  echo "nvidia-smi absent: driver not installed"
fi

echo "== toolkit =="
(command -v nvcc >/dev/null 2>&1 && nvcc --version | tail -2) || echo "nvcc absent"
ls -d /usr/local/cuda-12* 2>/dev/null || true

echo "== torch =="
python3 - <<'PY' 2>/dev/null || echo "no python3 torch"
try:
    import torch
    print("torch", torch.__version__, "cuda", torch.version.cuda, "avail", torch.cuda.is_available(), "n", torch.cuda.device_count())
    for i in range(torch.cuda.device_count()):
        p = torch.cuda.get_device_properties(i)
        print(f"  gpu{i}", p.name, f"{p.total_memory/2**30:.1f} GiB", "sm", f"{p.major}{p.minor}", "bf16", torch.cuda.is_bf16_supported())
    if torch.cuda.is_available():
        import time
        a = torch.randn(8192, 8192, device="cuda", dtype=torch.float16)
        b = torch.randn(8192, 8192, device="cuda", dtype=torch.float16)
        for _ in range(3): c = a @ b
        torch.cuda.synchronize(); t0 = time.time()
        n = 10
        for _ in range(n): c = a @ b
        torch.cuda.synchronize(); dt = (time.time() - t0) / n
        tflops = 2 * 8192**3 / dt / 1e12
        print(f"  fp16 matmul: {tflops:.1f} TFLOPS sustained (one card)")
except Exception as e:
    print("torch check failed:", e)
PY

echo "== host limits that bite training =="
nproc; free -g | head -2; df -h / /mnt 2>/dev/null | tail -2
echo "== cuda13 check =="
if command -v nvcc >/dev/null 2>&1; then nvcc --version | grep -o 'release [0-9.]*'; fi
echo "note: V100 is sm_70. CUDA 13+ dropped Volta; stay on CUDA 12.x and driver 580."
