# Sim farm spec

Status: **parked**. Phase: **specification**. Updated September 30, 2026.

The build is not in progress. This file is the current plan, scope, and focus. The research record is [SIMFARM_RESEARCH_HANDOFF.md](SIMFARM_RESEARCH_HANDOFF.md). Candidates to read before the next implementation pass are in [STACKS_TO_RESEARCH.md](STACKS_TO_RESEARCH.md).

## Focus

The agent is a **drone**. A sliding box, a free camera, a wheeled robot, or a quadruped does not satisfy this spec.

The product is still the repeatable pipeline: capture becomes usable geometry, geometry becomes sensing and physics, physics becomes a learned behavior, and one Terminal command runs that loop on a Mac.

Simple geometry is the first proving ground. One real scene comes after a synthetic drone can fly the contracted task. Throughput is measured after that, not before.

## Scope

In scope when work resumes:

- A written mission contract: gates, pass commands, success rate, file ownership, and what the MacBook Air may run.
- A drone body in meters, with mass, size, and actuators written down.
- One indoor task in a simple room, then the same task through one Terminal command.
- One real place through the same environment interface, after the synthetic gate passes.
- Many copies of that world, with a measured step rate and memory use.
- The Mac mini M2 over Tailscale only for a heavy bake or a sweep the Air should not run.

Out of scope while parked, and out of the first gate even after resume:

- Photo reconstruction, COLMAP, OpenMVS, MLX, and a custom PPO.
- Moving the project onto the Mac mini.
- Treating the parked planar prototype as the drone.

## Plan

Work stays in spec until the open questions below are answered. After that, the order is:

1. Mission contract, including the pass command for each gate.
2. Gate A. A synthetic drone flies the contracted indoor task. The reward must prefer reaching the goal over crashing and over waiting out the clock. Evaluation reports successes on held-out starts.
3. Gate B. One Terminal command trains and evaluates that scene from a seed.
4. Gate C. One real place enters through the same interface. The source is whatever the open questions lock. Dense photo work runs on the Mac mini only if the Air is the wrong machine.
5. Gate D. Many environments. Record steps per second and memory. Scale up only after that measurement.

When implementation resumes, three Luna panes do the work and one Droid pane runs the pass commands without patching. The orchestrator reads each result, reruns the pass command, and assigns the next gate in the same session. A smoke test is not the end of a gate.

## Parked prototype

This exists on the MacBook Air and is **not** the drone gate. It is a 0.2 m box on X/Y sliders in `simfarm/worlds/room_a`, with eight forward rangefinders, Gymnasium, MuJoCo, and Stable-Baselines3 PPO on CPU.

Checked in that session:

- `SMOKE_OK same_seed=True moved=True obs_len=10` on Python 3.12.14, arm64.
- 13 unit tests, OK.
- PPO, 8,192 steps, seed 0, saved at `simfarm/runs/room_a_ppo_seed0.zip`.
- Held-out evaluation, 5 episodes, 0 successes: random −2.544 (154.4 steps), scripted −1.300 (30.0 steps), PPO −4.000 (400.0 steps).

The PPO result is the full 400-step timeout. Waiting scores about −4. Collision ends sooner and can score better than waiting. The goal is inside the room at (5.0, 3.0). The body cannot reach the doorway. Those are defects in the prototype, not a drone baseline.

Installed for that prototype only: numpy, mujoco, gymnasium, stable-baselines3. No further installs while parked.

## Open questions

Drone focus is decided. These five are not.

1. **First skill.** Recommended: fly from a start pose, through the doorway, to a 3D goal without touching the room. Landing, outdoor flight, and camera tracking would be later gates.
2. **First body.** Recommended: a small quadrotor with thrust and tilt, mass and size written down. A point that slides in X, Y, and Z does not count. Crazyflie-scale and Skydio-scale vehicles do not fit the same room. See the research note.
3. **First eyes.** Recommended: range rays plus the drone’s own position and velocity until the route is solvable. Depth and object categories are the next sensing gate.
4. **First real place.** Recommended: no photos until the synthetic drone hits the success bar. First real input is a mesh or a measured room. Phone or drone pictures come after that.
5. **Pass bar.** Recommended: 8 successes out of 10 held-out starts, no collision, same seed reproducible from one Terminal command.

## Machines

Spec and the light loop stay on this MacBook Air. The Mac mini M2 is not required to continue the spec, and the project does not move there for the first gates.
