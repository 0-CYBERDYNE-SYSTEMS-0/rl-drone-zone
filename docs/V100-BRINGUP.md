# V100 bring-up (cmi-ai)

Two V100s are going into the Precision 5820 Tower. This is the checklist that decides whether they work, in the order that bites.

## 1. Physical, before power-on

- **Card format.** PCIe only. SXM2 boards do not fit a tower without an SXM baseboard — check the listing/part number before unboxing.
- **Variant.** 16 GB or 32 GB HBM2 changes the ceiling (DINOv2-L, batch sizes); record it.
- **PSU.** Two 250 W cards plus an 85 W Xeon and drives need the **950 W** unit. Dell shipped this chassis with 425/685/950 W options; read the label on the unit, it is not visible from software.
- **Power connectors.** Each V100 PCIe takes **1× 8-pin EPS/CPU-keyed + 1× 6-pin PCIe** (NVIDIA's V100 PCIe product brief). The 8-pin is keyed differently from a normal PCIe 8-pin — you may need an EPS adapter, and you need four connectors in total for two cards.
- **Slots.** Use the two x16 slots; confirm with `sudo dmidecode -t slot` once a card is in.
- **Above 4G decoding.** Enable it in BIOS. Without it a 32 GB card will not map its BAR; `tools/v100-bringup.sh` prints BAR1 so you can see the failure.
- **Cooling.** V100 PCIe cards are blower-style, but two 250 W units in this chassis want the front GPU fan assembly fitted. Expect it to be loud under load.
- **Remove the K4200.** It is the only GPU now, has no driver, and would take a slot.

## 2. Software, in this order

The rule that overrides everything: **stay on CUDA 12 and driver 580.** CUDA 13 removed Maxwell/Pascal/Volta, and 580 is the last driver branch that supports Volta (security support runs to 2028).

```sh
# driver only — no toolkit needed if every workload uses wheels
sudo ubuntu-drivers install nvidia-driver-580     # or NVIDIA's .run 580.xx
# verify
nvidia-smi -L && nvidia-smi --query-gpu=name,memory.total,compute_cap,driver_version --format=csv

# python env
curl -LsSf https://astral.sh/uv/install.sh | sh
cd ~/rl-drone-zone/simfarm && uv sync
uv pip install torch --index-url https://download.pytorch.org/whl/cu126   # pin 2.9.x
```

Do not `pip install torch` from default PyPI and do not accept a `cu13x` wheel: both break sm_70. JAX has the same rule — `jax[cuda12]` is the last line targeting Volta.

Known non-starters on Volta, regardless of driver: `flash-attn 2` (sm_80+), bf16 autocast (use fp16 + GradScaler), TF32, and **Isaac Sim / Isaac Lab** (RT cores required; minimum is an RTX 4080).

## 3. Prove it

```sh
bash tools/v100-bringup.sh
```

It prints both cards, BAR1, ECC, power limit, sustained fp16 matmul TFLOPS, and fails loudly if the driver or torch is missing. Expect roughly 90–110 TFLOPS fp16 per card in a large matmul; anything near half that means a power, thermal or link-width problem (check `pcie.link.width.current` is x16).

Then, for this project:

```sh
cd simfarm && uv run python -m unittest discover -s tests -v
uv run python scripts/smoke_env.py
```

## 4. After it works

- Decide the split: `cmi-ai` trains, `cmi-node-01` serves.
- Record measured numbers in `docs/TRAINING.md` — steps/s for MuJoCo, images/s for a detector fine-tune — before planning anything larger.
