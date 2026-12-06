# Stacks and elements still worth researching

Status: reading list for the parked spec. Nothing here is adopted. Nothing here should be installed while the project is parked.

Checked September 30, 2026, from public project pages. Re-check versions and Apple Silicon wheels before any trial. The architecture audit lives in [SIMFARM_RESEARCH_HANDOFF.md](SIMFARM_RESEARCH_HANDOFF.md). Current scope is [SPEC.md](SPEC.md).

## Already in the parked prototype

Use these as the CPU reference if the drone gate stays on MuJoCo. They do not make the current body a drone.

| Piece | Role | Note |
| --- | --- | --- |
| MuJoCo | CPU physics, MJCF, rangefinders | Already imported by `simfarm`. |
| Gymnasium | `reset` / `step` contract | Already used by `RoomAEnv`. |
| Stable-Baselines3 PPO | Small MLP on CPU | 8,192-step run exists. SB3’s own guidance prefers CPU PPO for small non-image policies. |
| numpy | Arrays | Already a dependency. |

## Drone body

The spec needs a real quadrotor description. These are the first things to read.

| Item | Why it may matter | Limit |
| --- | --- | --- |
| [MuJoCo Menagerie Crazyflie 2](https://github.com/google-deepmind/mujoco_menagerie/blob/main/bitcraze_crazyflie_2/README.md) | MIT MJCF. Mass about 0.027 kg, free joint, combined thrust and body moments. Small enough for a 6 m room. | Menagerie lists 0 joint DoFs and no MJX mark. The README says control ranges are arbitrary and still need tuning. |
| [MuJoCo Menagerie Skydio X2](https://github.com/google-deepmind/mujoco_menagerie/blob/main/skydio_x2/README.md) | Apache-2.0 MJCF of a larger real quadrotor. | Same Menagerie row: not marked MJX. A larger airframe may not fit the current doorway or room. |
| [robot_descriptions](https://github.com/google-deepmind/mujoco_menagerie/blob/main/README.md) and [mujoco-menagerie on PyPI](https://pypi.org/project/mujoco-menagerie/) | Load those MJCF files without copying XML by hand. | A loader is not a flight controller. Confirm the Crazyflie and Skydio entry names before use. |
| Menagerie control notes | Thrust and moment actuators on a site, not four separately simulated propellers. | Good enough to ask whether gate A needs blade physics. |

Room scale is part of the body research. A nano-quad and a Skydio-class quad are different tasks inside a 6 m by 4 m room with a 0.9 m door.

## Other flight simulators

Read for task design, hover baselines, and aerodynamics. Adopting one of them would drop the MuJoCo prototype. That is a spec decision, not a silent swap.

| Item | Why it may matter | Limit |
| --- | --- | --- |
| [RotorPy](https://pypi.org/project/rotorpy/) 3.0.0 | Python multirotor dynamics, Crazyflie parameters, a Gymnasium `QuadrotorEnv`, batched rollout, and a simple camera in v3. | Separate physics from MuJoCo. PyPI page checked September 30, 2026. Not run here. |
| [gym-pybullet-drones](https://github.com/learnsyslab/gym-pybullet-drones) | Gymnasium plus SB3 examples, including hover, and a PID baseline. A 2026 refactor says it was tested on Apple Silicon / macOS 26. | PyBullet, not MuJoCo. Current Python needs a source build of PyBullet on macOS. The older UTIAS tree is a different snapshot. |
| PX4 SITL and Betaflight SITL | A path if the learned policy must sit on a real flight stack. gym-pybullet-drones has a Betaflight example. | Firmware-in-the-loop is a later gate. It is not required to prove an indoor MuJoCo route. |

AirSim, Flightmare, Isaac Sim, and OmniDrones show up as comparisons in those projects. They pull Unreal, Unity, or NVIDIA stacks. They stay off the Air spec unless a later gate demands photoreal pixels or a CUDA batch.

## Flight elements that change the reward

Research these as behaviors, not as libraries.

- Hover before waypoint. A policy that cannot hold altitude will never thread a door.
- Thrust and tilt limits versus a velocity command. The parked env commands planar speed. A quadrotor does not.
- Prop or body contact. Menagerie models may collide as one body. Blade sweep is a separate question.
- Indoor aerodynamic extras: ground effect, wall effect, downwash between drones. RotorPy and gym-pybullet-drones mention pieces of this. Leave them until a single drone flies.
- Control split: low-level attitude tracked by a PID, with the learner issuing velocity or waypoints. That is the usual way a first PPO run survives. End-to-end thrust from pixels is a later gate.
- Seeded wind. Useful for a robustness gate, not for the first success bar.

## Sensing

| Item | Why it may matter | When |
| --- | --- | --- |
| MuJoCo rangefinders | Already the parked observation. Cheap, CPU, no image stack. | First drone gate if the open question stays “rays first.” |
| MuJoCo camera / depth | The destination observation is a small depth image plus object class. | Next sensing gate, after a policy can fly. |
| Geom and body ids as categories | Object class without a vision model. | Same later sensing gate. |
| RotorPy’s simple camera | A reference for a non-photoreal image on a quadrotor env. | Only if the spec leaves MuJoCo. |
| MLX rays | Batched primitive depth on the Apple GPU. | After a CPU reference and a measured bottleneck. See the handoff. Do not start here. |

## Scene intake

The handoff already ranks these. Short version for the drone spec:

| Route | Research when | Do not forget |
| --- | --- | --- |
| Measured room or primitives | First real place, if question 4 stays a measured room. | Meters, Z up, doorway width versus the chosen airframe. |
| Mesh export (scan app or Polycam-style GLTF) | A mesh already exists. | Visual mesh and collision boxes are different. A splat is not a collider. |
| COLMAP sparse, then a real dense mesh (OpenMVS or a packaged tool) | Photos are the only input. | Sparse points are not walls. Stock Mac COLMAP dense stereo was not a CPU fallback in the audit. |
| Remote CUDA bake, simulate locally | The photo set is large. | Mac mini M2, or another machine, only for the bake. Training stays a separate step. |

## Learning and the farm

| Item | Why it may matter | Limit |
| --- | --- | --- |
| SB3 `DummyVecEnv` / `SubprocVecEnv` | Many copies of one drone env. | Measure on the Air before raising the count. |
| Reward shaping for flight | Progress toward the goal must beat both a crash and a timeout. The parked reward does the opposite. | A library will not fix a bad reward. |
| A scripted hover or waypoint tracker | The evaluation needs a baseline stronger than “drive at the goal.” | Write it against the drone API. Do not grade the parked slider script. |
| RLX | MLX-side learner if image batches become the product. | The handoff says the macOS/Xcode 26 build was not clean. Trial alone before it is required. |
| MJX | Batched MuJoCo on GPU. | Menagerie marks both drones as not MJX. Apple GPU support is a separate question. |

## Leave alone during spec

These were already judged as the wrong first move. They stay on the list only so a later pass does not restart them by accident.

- A custom PPO.
- MLX as the physics engine before one drone flies on CPU.
- Poisson meshing of sparse COLMAP points.
- RealityKit, Object Capture, and PhotogrammetrySession as the required path. A scan-app export can still be researched as an input file.
- Isaac, Warp, PhysX, and AirSim on this MacBook Air.
- `.spack` or any custom world format before `scene.json` plus MJCF fails a real scene.
