# Run it on cmi-node-01

This is the inference box. Two P4000s, both ~7.4 GB full with the `strata` Qwen server, and 53 of 61 GiB RAM already used. The prototype runs here, on CPU, but it is not the machine for training until that workload moves.

```sh
curl -LsSf https://astral.sh/uv/install.sh | sh
export PATH="$HOME/.local/bin:$PATH"
git clone https://github.com/0-CYBERDYNE-SYSTEMS-0/rl-drone-zone.git
cd rl-drone-zone/simfarm
uv sync
uv run python -m unittest discover -s tests -v
uv run python scripts/smoke_env.py
```

Measured here on 2026-12-05: 13/13 tests, `SMOKE_OK`, **15,121 env steps/s** single core. `uv` + mujoco/gymnasium installed in ~35 s with the existing workload running.

Constraints to respect:

- **Do not start GPU training here while `strata` is running.** It already owns ~14.6 GB of the 16 GB total. Check first: `nvidia-smi --query-compute-apps=pid,process_name,used_memory --format=csv`.
- **Do not stop `strata` without the owner's agreement.** It serves another user's model.
- **RAM is tight** (8 GiB available). `uv sync` and SB3 fit; large replay buffers or vectorised envs may not.
- **Docker needs sudo** for `tds`; the socket is not in the `docker` group.
- 1.4 TB free on `/` — the best scratch space of any machine we have.

If the P4000s ever free up, they are Pascal (CC 6.1): PyTorch works on `cu126` wheels, but there is no bf16, no flash-attention 2, and Isaac Sim/Lab will not run (no RT cores). A 640 px detector fine-tune across both cards is the realistic ceiling.
