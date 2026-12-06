# Simfarm research handoff

Written September 30, 2026. Research snapshot: September 29, 2026.

## Current status — parked in SPEC

Later on September 30, 2026, the project was parked. The living plan is [SPEC.md](SPEC.md). Stacks still worth reading are in [STACKS_TO_RESEARCH.md](STACKS_TO_RESEARCH.md). A visual board is `simfarm-gallery.html`.

**Phase:** specification. **Focus:** a drone, not a generic navigator. **Build:** paused. Do not install more packages or extend the prototype until the open questions in SPEC.md are answered.

The sections below are the research record. Where they say the first agent is unset, or that no simulation stack was installed, that describes this research pass. A later parked prototype did install a CPU loop on the MacBook Air. That prototype is a sliding box, not a drone, and its policy did not reach the goal. SPEC.md has the evidence.

This document consolidates the research dashboard, the goal interpretation discussed afterward, the independent Luna review, and the original supplied handoff. It is a research and architecture document. No simulation stack was installed or implemented during the research pass that produced this file. Version and availability statements reflect the research snapshot, rather than a new September 30 verification.

## My understanding of the goal

The intended destination is a repeatable pipeline that turns real places into lightweight training worlds and runs many simulated agents inside them on an Apple Silicon Mac. Phone or drone images, scans, or measured layouts become environments. Agents receive small observations such as depth and object categories, and a learning loop trains useful behavior. The process should eventually run from Terminal without repeatedly assembling tools by hand.

The underlying problem is connecting **capture → usable geometry → sensing and physics → learning** while keeping setup, memory use, maintenance and runtime manageable. A 3D scan alone does not supply a simulation world, physical model, task definition, or learning system.

There is a clear path to a working first system. Its eventual speed, capacity, reconstruction quality and real-world transfer remain to be demonstrated. Prove one complete loop with simple geometry, bring in one real scene, then accelerate the measured bottlenecks. Simple geometry is the proving ground; the destination is the repeatable scene-to-training pipeline.

**Navigation was a provisional starting assumption.** At the time of this research, the first agent had not been established: free-flying camera, drone, wheeled robot, quadruped, or manipulation. That choice determines the dynamics, contacts, observations and evaluation requirements. A free-flying camera prototype would not validate drone flight dynamics or control.

The current focus is a drone. See [SPEC.md](SPEC.md). The paragraph above is the research-time reading, not the parked spec.

## Constraints and evidence status

- The user authorized read-only research, reconsideration of the proposed design, an HTML explanation, and a Luna worker/validator at max effort. This Markdown file is the subsequently requested handoff.
- The supplied team's memo proposed a Terminal workflow and avoiding Xcode IDE, RealityKit, Object Capture and PhotogrammetrySession. Those are starting assumptions from the memo, not separately confirmed absolute requirements for every alternative.
- The research investigated simpler options, including exported scans, packaged reconstruction, remote asset baking and a reduced CPU baseline.
- Local read-only checks observed arm64, macOS 27.0, Homebrew, uv, Python, Node and an active Command Line Tools path. COLMAP was not found on PATH at that time.
- The memo's M2 Pro / 32 GB target was not independently verified. Hardware queries were restricted.
- No simulation packages were installed, imported, compiled, trained or benchmarked. No capture service, account or external simulation system was changed.
- The HTML's JavaScript syntax, element references, 18 recommendation combinations, memory arithmetic, invalid inputs, tab selection and keyboard logic passed offline checks. Rendered visual verification did not complete: the sandbox blocked the headless browser, and the app browser rejected local-file URLs.
- GPT-6 Luna at max effort independently checked the principal architecture and claims. Its material OpenMVS qualification is incorporated below: development documentation is not proof that a tagged binary includes those capabilities.

## How to use this handoff

The next sections preserve the dashboard's recommendation, alternatives, stack, audit, implementation gates and primary-source links. The original memo is archived at the end so that its code sketches and claims remain available in context. Commands throughout are reference material; none authorize installation or execution by themselves.

## Recommendation and machine observations

**My recommendation · an engineering judgment**

### Start with a room made of simple shapes.

Use a measured layout or procedural room, MuJoCo CPU physics and rays, a Gymnasium environment, and Stable-Baselines3 PPO on CPU. Learn one navigation task before making reconstruction or a custom GPU renderer part of the critical path.

This preserves the Terminal workflow and avoids a custom physics binding, ray engine, binary format, and PPO implementation in the first version. A Gymnasium wrapper still needs to be written. MuJoCo supplies ray APIs; SB3 explicitly recommends CPU PPO for small non-image policies. [Ray API](https://mujoco.readthedocs.io/en/stable/APIreference/APIfunctions.html#mj-multiray) · [PPO guidance](https://stable-baselines3.readthedocs.io/en/master/modules/ppo.html)

*Fewest custom components*  *Works without real photos*  *Throughput unmeasured*

**What changes the choice?**

- **Actual room required immediately?**; Import a scan, then build simple colliders around it.

- **Only photos available?**; COLMAP gives poses and sparse points. Add a real mesh reconstruction stage.

- **Hundreds of depth-camera environments?**; Prove a CPU reference, then evaluate MLX rays and an on-device simulator.

- **Quadruped locomotion or manipulation?**; Prioritize robot model, contact behavior, and control before camera throughput.

### A smaller first pipeline

Proposed architecture, not an implemented system

01 / WORLD

#### Layout + primitives

JSON measurements, MJCF walls, boxes, door openings, start and goal positions.

02 / ENVIRONMENT

#### MuJoCo + Gymnasium

CPU dynamics, distance rays, bounded actions, seeded resets and explicit terminal states.

03 / LEARNER

#### SB3 PPO, CPU

A small MLP policy. First use 1 environment, then benchmark 8–32 as trial batch sizes.

04 / EVIDENCE

#### Held-out evaluation

Compare random and simple scripted policies, then the learned policy across seeds.

#### The biggest correction: sparse points are not a dependable room surface.

Poisson needs oriented surface samples. Estimating normals on sparse SfM landmarks cannot recover missing walls, doorways, or free space reliably. A watertight result can still be geometrically wrong. Use a dense scan, real MVS, or explicit structural proxies. This is an inference from the sampling requirements and COLMAP's sparse/dense separation. [Open3D reconstruction](https://www.open3d.org/docs/release/tutorial/geometry/surface_reconstruction.html) · [COLMAP pipeline](https://colmap.github.io/tutorial.html)

### What is known about this machine

**Observed**

**arm64 · macOS 27.0** Read from uname and sw_vers.

**Observed on PATH**

**Homebrew + uv** Presence checked; package compatibility was not tested.

**Observed**

**Command Line Tools** Active developer path points to CLT.

**Unverified**

**Chip model + RAM** M2 Pro / 32 GB is a handoff assumption. Hardware queries were restricted.

COLMAP was not found on PATH. Python and Node were present. No simulation packages were installed, imported, compiled, trained, or benchmarked. Only the dashboard and local review files were created during that investigation; this Markdown export was added afterward.

### Decision branches represented by the dashboard

| Starting condition | Suggested route | Important limitation |
| --- | --- | --- |
| Measurements or synthetic room | Primitives + MuJoCo + CPU PPO | Validates the software loop, not real-room transfer. |
| Existing scan or triangle mesh | Sensor/visual mesh + separate primitive colliders | Verify meters, axes, doors, free space and ray/collision agreement. |
| Photos only, retaining capture restrictions | COLMAP SfM + separately validated dense reconstruction or structural proxies | Stock Mac COLMAP dense stereo is not a CPU/Metal fallback. |
| Photos only, allowing capture applications | Trial a scan export or packaged photo tool; consider a remote asset bake if permitted | Export, cost, scale, data-processing behavior and actual quality need a sample check. |
| Robot control or contacts | Validate intended robot, actuators, timestep, contacts and proprioception first | A fast renderer does not validate physical behavior. |
| High batch throughput | CPU reference, then MLX primitive rays and batched kinematic dynamics; evaluate RLX later | CPU MuJoCo plus GPU rays remains a hybrid with synchronization costs. |

## Options and architectural alternatives

### Five routes, with different kinds of work

Effort labels are qualitative judgment, not measured schedules.

| Route | What it buys | Setup / integration | When I would choose it |
| --- | --- | --- | --- |
| **A. Measured / procedural**; *Default first version* | Known geometry, correct scale, simple collision shapes. | Lowest; Still needs task + env code. | Navigation, sensors, rewards, and policy learning are the immediate goal. Little capture realism; no photo pipeline. |
| **B. Existing scan / mesh**; *Best room-fidelity shortcut* | Real shape without building photogrammetry yourself. | Moderate; Capture/export + collider authoring. | A usable mesh exists, or you can scan the room. Preserve a visual/ray mesh; use separate wall and object colliders. Verify scale and openings. |
| **C. COLMAP + OpenMVS CPU**; *Photos-only local route* | An open-source, conventional photos-to-mesh pipeline. | Moderate to high; Binary/version and data quality risk. | Photos and local processing are mandatory. COLMAP SfM → OpenMVS densify → mesh → simplify. Prefer a compatible released binary before considering a source build. CPU performance, exact version and room quality still need a trial. |
| **D. Packaged / remote reconstruction**; *Conditional shortcut* | Outsource reconstruction setup; keep simulator local. | Lower local setup; Money, service, export constraints. | You prefer a scan app or a packaged photogrammetry tool over compiling MVS. For large photo jobs, a temporary Linux CUDA worker is another option. Check export, rights, costs and one real sample before committing. |
| **E. MLX simulation core**; *Speed-focused research* | Custom batched rays and simple dynamics on the Apple GPU. | Highest custom code; Performance design + validation. | Large batches of small depth observations are the product. Start from analytic primitives, keep a CPU reference, and port incrementally. CPU MuJoCo coupled to GPU rays is a hybrid, not an all-GPU simulator. |

Evidence: [OpenMVS optional CUDA](https://github.com/cdcseacave/openMVS/blob/master/BUILD.md) · [MLX custom kernels](https://ml-explore.github.io/mlx/build/html/dev/custom_metal_kernels.html). The relative effort and route selection are my analysis.

**If capture apps are allowed**

#### Import a mesh from a scan app

Polycam documents mesh exports including GLTF; additional formats depend on plan and capture mode. Check a sample export for actual triangles, scale, normals, and missing walls. A splat export is a different asset.

This relaxes the Terminal-only capture assumption. A phone LiDAR scan also requires a supported device; none was verified here.

[Official export / plan details](https://poly.cam/pricing/basic-plan)

**If photos must stay local**

#### Trial a packaged photo tool

Agisoft Metashape lists Apple M1/M2 processors among its supported configurations. It is a candidate for replacing reconstruction setup with an application workflow.

A commercial license and UI workflow may be easier, but Apple GPU speed was not established here. The official page describes OpenCL/CUDA acceleration; don't assume a Metal fast path.

[Official system requirements](https://www.agisoft.com/index.php?id=49)

**If remote compute is allowed**

#### Use CUDA only for asset baking

Run dense reconstruction on a Linux NVIDIA worker, export the mesh, then simulate on the Mac. Keep reconstruction offline from training; its runtime does not have to match the simulator's runtime.

This is an architecture option, not a provider recommendation. It adds account, cost, upload and reproducibility work. No service was used or priced.

[COLMAP CUDA Docker support](https://colmap.github.io/install.html)

#### New shortcut to trial: OpenMVS as one reconstruction package

The newer *develop-branch* usage guide describes native `CreateStructure` SfM, CPU SGM, and prebuilt macOS arm64 packages. If those capabilities are present in a suitable released binary, OpenMVS could replace both the separate SfM tool and the MVS source build.

This is a promising candidate, not verified packaging: the release page identifies v2.4.0 as the latest tagged software release, and the exact Mac asset / feature match was not established. Trial one small room before adopting this shorter pipeline. [New usage guide](https://github.com/cdcseacave/openMVS/blob/develop/docs/wiki/Usage.md) · [Release history](https://github.com/cdcseacave/openMVS/releases)

### Other possibilities worth keeping in view

#### Reconstruct a structural proxy rather than a complete photo mesh

For navigation, fit or author floors, walls and furniture boxes, preserving doorway widths and clearance. COLMAP poses and sparse points can help place these, but human review or additional depth observations may still be needed.

COLMAP also exposes a Delaunay mesher for sparse or dense clouds with visibility voting. Treat sparse meshing as a trial, not an automatic room-collider guarantee. It may reduce dependencies, but it cannot create evidence for unseen surfaces. [Official mesher description](https://colmap.github.io/cli.html)

#### Keep splats or neural reconstruction as a visual experiment

A Gaussian scene can support novel-view imagery, but it is not automatically a watertight contact mesh or a semantically labeled simulator world. Mesh extraction is a separate algorithm and quality gate. The handoff's named MLX splat packages were not established as a dependable mesh-production path in this review.

Choose this only if appearance is the goal and a separate collision representation is acceptable. It adds research scope to the current depth/physics objective.

#### Relax the ban on Apple capture APIs only if it improves the capture experience

The default recommendation retains the handoff's avoidance of Object Capture and RealityKit. A turnkey capture app could still use Apple APIs internally. Decide whether the restriction is “no Apple capture code to maintain” or “no Apple capture APIs anywhere”; those lead to different options.

The simulation interface should accept ordinary geometry exports either way. No Apple capture application or API was invoked here.

## Stack, assets, memory and performance

### Keep the stack small, add pieces when needed

Suggested package ownership

Environment 

**uv + native Python 3.12**  *First version*

One isolated project and a lockfile. Check the project's interpreter with `platform.machine()`; use arm64. Existing Homebrew and CLT can be retained.

World & physics 

**MuJoCo + NumPy**  *First version*

Use MJCF and simple colliders, built-in dynamics and CPU rays. The Python package includes the native library. [Install docs](https://mujoco.readthedocs.io/en/stable/python.html)

Task & learner 

**Gymnasium + Stable-Baselines3**  *First version*

Write a wrapper for reset/step/spaces. Use CPU PPO with a small vector observation first. SB3 brings PyTorch; that is a package tradeoff for avoiding a new PPO implementation. [PPO docs](https://stable-baselines3.readthedocs.io/en/master/modules/ppo.html)

Mesh import 

**trimesh + optional Open3D**  *When importing assets*

Load and inspect geometry. Open3D 0.20.0 lists a CPython 3.12 macOS arm64 wheel, so the handoff's wheel concern is less severe today. A listed wheel is not an installation test on this OS. [Published wheels](https://pypi.org/project/open3d/)

Photo ingest 

**Homebrew COLMAP 4.x**  *Only for photos*

Use incremental mapping first, global mapping when appropriate. Homebrew lists 4.2.0 and Apple Silicon bottles. Add pycolmap only if Python control removes real orchestration work. [Formula](https://formulae.brew.sh/formula/colmap)

Dense surfaces 

**OpenMVS CPU / external bake**  *Separate asset stage*

Dense surface recovery comes before cleanup. Newer OpenMVS usage docs describe macOS arm64 binaries and CPU SGM. Verify the exact release asset and command support before relying on them; a source build is a fallback, not the first choice. [Build dependencies](https://github.com/cdcseacave/openMVS/blob/master/BUILD.md)

Solid operations 

**manifold3d**  *When solid booleans help*

Useful for constructing valid solids and reliable booleans. It expects manifold input and is not a general repair engine for arbitrary broken scans. [Input requirements](https://github.com/elalish/manifold)

GPU path 

**MLX + custom kernels / RLX**  *After profiling*

MLX supports Python-defined Metal kernel bodies. RLX is a candidate MLX learner, but its dependency list also includes envpool, torch and logging tools; it is not necessarily the lightest install. Pin a reviewed revision and verify the environment adapter. [MLX API](https://ml-explore.github.io/mlx/build/html/dev/custom_metal_kernels.html) · [RLX dependencies](https://github.com/noahfarr/rlx/blob/main/pyproject.toml)

#### One world, two representations

Use a detailed mesh for sensor rays or visual inspection, and thin wall boxes / object primitives for collision. MuJoCo normally convexifies collision meshes; one convex hull around a whole room can fill the room's interior. Match both representations in scale and coordinates. [Collision behavior](https://mujoco.readthedocs.io/en/stable/computation/index.html#collision-detection)

#### Simple asset contract before .spack

- `scene.json`: version, meters, axes, transform, source, semantic map and checksums.

- `world.xml`: colliders, camera, robot and physical parameters.

- `visual.obj` or PLY: optional triangle surface for sensor reference.

- `vertices.npy`, `faces.npy`: optional arrays for a later GPU renderer.

Proposed schema. Use ordinary inspectable files first; NumPy's .npy format can support mmap. Disk mmap does not imply zero-copy MLX GPU residency. Introduce .spack only after loading or memory sharing becomes a measured bottleneck.

#### Randomization needs a task model

A seed and lightweight parameters are useful, but scaling a world changes clearance and potentially mass, inertia and timestep requirements. Albedo tint has no effect on a depth-only learner.

Start with spawn/goal variation and obstacle arrangements. Then add sensor noise, latency and relevant physical variation. Semantic observations need an explicit geom-to-class mapping, not just a second output channel.

### What to measure before choosing the GPU route

| Measure | Why it affects the decision |
| --- | --- |
| Step time by phase | Separate dynamics, rays, observation assembly, transfers/synchronization, and PPO updates. |
| 1 → 8 → 32 → larger batches | These are trial sizes, not supported capacity claims. CPU process overhead can dominate small environments. |
| MLX evaluated latency | Warm up first; force evaluation / synchronize around timing. Lazy dispatch time is not GPU completion time. |
| Peak memory and stable operation | Include rollout history and policy state. Unified memory still needs a budget and explicit data conversion. |
| Depth agreement and policy quality | Compare GPU rays to a reference; verify near/far clipping, missed hits, inside origins, and semantic IDs. |

The handoff's 5 ms at 256 environments, 512/1024 live batches, 10–40 minute room bake, and tens of thousands of steps per second are unverified targets. This review ran no performance benchmark.

### Observation-buffer arithmetic

These are calculated storage sizes, not GPU performance or total memory estimates.

Let `N` be environment count, `R` square image width, `T` stored observation steps, and `B` bytes per pixel.

- Rays per observation batch: `N × R × R`.
- One observation batch: `N × R × R × B` bytes.
- Stored history: `N × R × R × B × T` bytes.
- Depth float32: `B = 4`.
- Depth float32 plus semantic uint16 IDs: `B = 6`.
- MiB uses `2^20` bytes; GiB uses `2^30` bytes.

| Environments | Resolution | Stored steps | Channels | Rays per batch | One batch | History |
| --- | --- | --- | --- | --- | --- | --- |
| 256 | 64 × 64 | 128 | Depth float32 | 1,048,576 | 4 MiB | 512 MiB |
| 256 | 64 × 64 | 128 | Depth + uint16 semantic IDs | 1,048,576 | 6 MiB | 768 MiB |
| 512 | 128 × 128 | 256 | Depth float32 | 8,388,608 | 32 MiB | 8 GiB |
| 512 | 128 × 128 | 256 | Depth + uint16 semantic IDs | 8,388,608 | 48 MiB | 12 GiB |

This assumes one stored observation per environment per step, without compression or duplicate buffers. It excludes learner activations, optimizer state, bootstrap observations, actions, rewards, geometry, scratch space and framework caches. Casting semantic IDs to float32 increases storage. Higher resolution increases both ray and policy compute.

## Top-to-bottom audit of the original handoff

### The handoff, read top to bottom

Retain the useful direction; correct the weak links.

*Keep*  *Qualify / defer*  *Correct*  *Updated since handoff*

**01 / OPENING LIMITS**

 *Qualify* 

#### Terminal + uv + CMake

The complete workflow can avoid the Xcode IDE; the GPU is reached through MLX.

Keep a wheel-first workflow. CMake/Ninja are optional until source builds are needed. MLX still uses Apple's Metal framework, so “zero Apple frameworks” is inaccurate; “no Apple capture or scene framework code” fits the proposed restriction. MLX source-build requirements differ from wheel installation. [MLX requirements](https://ml-explore.github.io/mlx/build/html/install.html)

**02 / TOOLCHAIN**

 *Keep, reduce* 

#### Homebrew + native Python

Install CLT, Homebrew, uv, COLMAP and a large Python package list up front.

CLT, Homebrew and uv already exist here. Use an isolated native Python 3.12 project and install only the chosen path later. Homebrew lists Apple Silicon COLMAP bottles, but bottle availability and CLI names depend on the actual version and OS. [Formula evidence](https://formulae.brew.sh/formula/colmap)

**03 / IMAGE PIPELINE**

 *Correct* 

#### Sparse is a separate product

JPGs → sparse COLMAP model → Poisson → simulation mesh.

COLMAP SfM recovers camera poses and landmarks. A dependable surface needs dense evidence or explicit geometric assumptions. Photos alone also need metric scale, axis alignment and camera handling before physics. Do not treat sparse export as a finished room asset. [Sparse / dense stages](https://colmap.github.io/tutorial.html)

**04 / COLMAP CLI**

 *Keep for SfM* 

#### Explicitly stop at sparse

`automatic_reconstructor --sparse 1 --dense 0` is the first stage.

That is a useful sparse-only intention. Verify the installed command's help and CPU options; current feature options use `FeatureExtraction` and `FeatureMatching`. Python examples containing ellipses are pseudocode. A model may have multiple disconnected components, and binary sparse output needs explicit conversion if a PLY is wanted. [CLI and model_converter](https://colmap.github.io/cli.html)

**05 / GLOMAP**

 *Update* 

#### Use COLMAP's global mapper

Add GLOMAP as a separate source build after COLMAP.

The separate GLOMAP project is deprecated and migrated into COLMAP. COLMAP 4.0 added `global_mapper` and `automatic_reconstructor --mapper GLOBAL`. Use the installed COLMAP capability; compare quality before switching. Global mapping is not guaranteed faster or better on your image set. [Migration notice](https://github.com/colmap/glomap) · [4.0 changelog](https://colmap.github.io/changelog.html)

**06 / DENSE OPTIONS**

 *Correct* 

#### COLMAP dense is not CPU fallback

“COLMAP automatic dense: CPU, slow, works” on this Mac.

The supported internal dense stereo path does not provide the implied Mac CPU fallback or a Metal backend. Current development docs also describe AMD HIP support, which does not solve Apple Silicon. Use OpenMVS CPU, an imported scan, or an external dense bake. [FAQ](https://colmap.github.io/faq.html#available-functionality-without-gpu-cuda) · [Backend details](https://colmap.github.io/install.html)

**07 / POISSON EXAMPLE**

 *Correct* 

#### Normals + coverage matter

Estimate normals on sparse PLY, run Poisson, decimate to 8,000 triangles.

Open3D documents oriented normals and Poisson's extrapolation in poorly sampled regions. The example does not establish reliable normal orientation or surface coverage. Decimation removes detail from the result; it cannot restore missing evidence. Ball pivoting and alpha shapes are not general substitutes for dense room reconstruction. [Reconstruction assumptions](https://www.open3d.org/docs/release/tutorial/geometry/surface_reconstruction.html)

**08 / OPEN3D WHEELS**

 *Update* 

#### arm64 wheels are available

Skip Open3D if native wheels are hard to obtain.

PyPI lists Open3D 0.20.0 macOS arm64 wheels, including CPython 3.12. Keep it optional, but don't reinvent surface tools just because an older package matrix was awkward. Resolve and verify the exact environment when implementation is authorized. [Wheel listing](https://pypi.org/project/open3d/)

**09 / SPECIALIZATION**

 *Correct repair assumption* 

#### Manifold is not universal repair

manifold3d repairs the scan into a watertight solid.

Manifold expects manifold meshes and can reject invalid imports; its Merge operation handles some small defects. Use it for solid construction and booleans after validation. Retain openings and floor continuity during cleanup; an “ugly” mesh is acceptable only if task geometry remains correct. [Manifold input requirements](https://github.com/elalish/manifold)

**10 / COLLISION & BVH**

 *Simplify first* 

#### Use existing geometry APIs

Use trimesh.collision, custom BVH, or a few AABBs.

trimesh collision relies on FCL bindings and is not itself a dynamics engine. MuJoCo rays and simple colliders avoid those extra first-version dependencies. A BVH can substantially reduce triangle work; failure of a hull benchmark does not prove a BVH cannot help. [FCL interface](https://trimesh.org/trimesh.collision.html) · [Existing ray routines](https://mujoco.readthedocs.io/en/stable/APIreference/APIfunctions.html#ray-casting)

**11 / WORLD PACK**

 *Defer optimization* 

#### Versioned ordinary files first

Immutable .spack geometry plus a 64-byte randomization header.

Good direction for later caching, but the schema and guarantees are still custom engineering. Record units, transforms, semantic IDs and provenance first. Treat scale as a physical change, not a harmless render transform. mmap storage and GPU buffers are distinct design decisions.

**12 / METAL KERNEL**

 *Correct executable claim* 

#### The sample is a sketch

The body string is the entire GPU renderer integration.

The sample declares output `depth` but writes `out`; `H`, `W` and `t_hit` are undefined. It contains no intersections or traversal. MLX's API makes kernel compilation convenient; it does not supply the renderer. Add output naming, shape/template constants, hit logic, bounds handling and a reference check. [Kernel interface](https://ml-explore.github.io/mlx/build/html/dev/custom_metal_kernels.html)

**13 / PHYSICS**

 *Keep MuJoCo first* 

#### Don't build two engines yet

MuJoCo wheels or Box3D C17 + CMake; contacts after a fast ray kernel.

MuJoCo packages its native library. Box3D's core has few dependencies, but calling it from Python adds a binding and API-maintenance job. Use Box3D if its rigid-body workload is a demonstrated need. For robot tasks, contact correctness is a first gate and cannot wait on the renderer. [MuJoCo package](https://mujoco.readthedocs.io/en/stable/python.html) · [Box3D core / build](https://github.com/erincatto/box3d)

**14 / TRAINING**

 *Evaluate RLX, don't assume* 

#### Full GPU rollout needs GPU dynamics

Swap the toy RLX env for a step() calling your ray kernel.

RLX reports high throughput for its bundled MLX-native environments. A new simulator still needs compatible batched state, actions, reset, terminal handling and learner inputs. A CPU MuJoCo step breaks the all-device loop. First validate established CPU PPO; later compare RLX at a pinned revision. [RLX architecture and examples](https://github.com/noahfarr/rlx)

**15 / ALLOW / SKIP TABLE**

 *Treat as constraints* 

#### Keep the scope, not every exclusion

Skip Meshroom, Apple capture frameworks, Isaac, Warp, PhysX, native windows.

Meshroom's release notes confirm no official macOS release and NVIDIA-dependent full reconstruction. The broader exclusions describe the handoff's scope, rather than a universal ranking of simulation tools. [Official Meshroom releases](https://github.com/alicevision/meshroom/releases) A supported exported mesh can remove reconstruction work without changing the simulator. Do not add OpenSfM, splat packages or alternative engines unless they solve a proven bottleneck.

**16 / TONIGHT'S LAYOUT**

 *Correct completeness claim* 

#### Stages and checks are missing

One scene script goes from sparse model directly to specialization and training.

The proposed script omits reliable surface recovery, scale/axis checks, collision authoring, task definition, semantic labeling and evaluation. Directory names and function sketches are not implementations. Split asset baking from reset/step/training, keep versioned artifacts, and fail the bake when geometry checks fail.

**17 / M2 PRO TARGETS**

 *Unmeasured* 

#### Targets are hypotheses

10–40 minute room bakes, 256–1024 environments and tens of thousands of SPS.

No benchmark, image count, collision workload, learner network or evaluated GPU timing substantiates these figures for this proposed system. Use them as questions for a trial. Capacity depends on observation history as well as live geometry; the memory calculator shows only part of that budget.

## Implementation plan, unresolved decisions and evidence

### A plan with stopping points

 *Future implementation · nothing executed*

Assumptions: the first task is room navigation; a Terminal-driven open-source runtime is preferred; Apple capture code remains optional. Change the first task to robot control if that is the real target.

01

#### Prove one environment is correct

Build a room from measured or procedural wall boxes, a doorway, an obstacle and a goal. Specify meters, axes, speed limits, observation, actions, rewards and success criteria. If contacts matter, use the intended robot and validate its basic motion here.

Gate: known wall distances match rays; resets repeat with a seed; collision shapes preserve the room's free space.

02

#### Prove learning before optimizing

Wrap the task in Gymnasium, check spaces and terminal/truncation semantics, run a random baseline and a simple scripted baseline, then SB3 PPO. Use fixed held-out scenes/spawns and multiple training seeds.

Gate: learned policy improves a declared metric over random, with logs and reproducible evaluation. Diagnose reward/task errors before adding GPU complexity.

03

#### Add one real-world asset

Import one room mesh, or trial the corrected photos-to-mesh path. Align and scale using a known distance. Review doors, floor, narrow gaps and obstacles; author colliders separately. Store source and transformation metadata.

Gate: dimensions and traversability match the scene; sensor and collision representations agree where the task depends on them.

04

#### Profile and change only the bottleneck

Measure CPU steps, observation generation, learner updates and memory. Compare small process batches. If image rays dominate, implement primitive MLX rays; then add a triangle BVH if required by real geometry.

Gate: GPU observations agree with the CPU reference and improve evaluated end-to-end throughput. Renderer-only speed is insufficient.

05

#### Build the farm after the loop is proven

Add manifests, content hashes, cached asset bakes, resumable jobs, dataset splits, automatic evaluation and explicit failure reports. For MLX-native kinematic worlds, then trial RLX integration. Keep contact-heavy MuJoCo as a separate measured path if needed.

Gate: a new scene can pass asset checks, run a deterministic smoke rollout, train, and report evaluation without manual hidden steps.

#### Proposed dependency commands — reference only

These commands change an environment and were **not run**. They show the smaller prospective install after choosing the CPU baseline. Exact resolved versions would be captured in uv.lock and verified in the implementation phase.

```bash
# Future CPU baseline; no reconstruction or GPU dependency required initially.
uv init simfarm
cd simfarm
uv python pin 3.12
uv add numpy mujoco gymnasium stable-baselines3

# Verify the project's native interpreter after setup.
uv run python -c 'import platform; print(platform.machine())'
# Expected: arm64

# Only if importing meshes:
uv add trimesh

# Only if photos become mandatory:
brew install colmap
# Inspect installed version/options before writing orchestration.
colmap automatic_reconstructor --help
colmap global_mapper --help

# Only for a later GPU trial:
uv add mlx
```

No curl installers, source builds, package changes or system updates are needed for this research deliverable. OpenMVS, Open3D, RLX and Box3D should each have their own bounded compatibility trial before becoming required dependencies.

#### Decisions still worth settling

The drone focus is now locked. The remaining questions, and the parked prototype, are in [SPEC.md](SPEC.md). The list below is the research-time list.

- Is the first agent a camera, a wheeled robot, or a quadruped?

- Must the policy see depth images, or are range rays enough for the first proof?

- Do exact real rooms matter immediately, or is a useful synthetic task enough?

- Does “no Apple frameworks” mean no Apple capture code, or no Apple-backed capture app?

- Are scan exports, paid reconstruction or remote asset baking acceptable?

#### What this review does not establish

Package installation on macOS 27, reconstruction success on your photos, actual chip/RAM, depth correctness, contact stability, policy learning, and performance all remain implementation checks.

Documentation establishes available APIs and package paths. The route ranking is analysis. The calculator is arithmetic. Neither is an empirical simulator benchmark.

### Primary-source evidence

Reviewed for this September 29 snapshot. Online project pages can change; exact versions should be pinned when building. Some documentation tracks development branches rather than Homebrew's stable package.

[01 · Homebrew COLMAP formula](https://formulae.brew.sh/formula/colmap)

Version and Apple Silicon bottle availability.

[02 · COLMAP GPU / CPU FAQ](https://colmap.github.io/faq.html#available-functionality-without-gpu-cuda)

The sparse-vs-dense limitation without CUDA; read alongside newer backend documentation.

[03 · COLMAP installation](https://colmap.github.io/install.html)

Homebrew path, CUDA Docker, and HIP/ROCm backend details.

[04 · COLMAP reconstruction tutorial](https://colmap.github.io/tutorial.html)

Separate SfM and MVS stages, sparse output, image matching and dense meshing.

[05 · COLMAP CLI reference](https://colmap.github.io/cli.html)

Current CPU option names, global mapper and sparse/dense Delaunay mesher.

[06 · GLOMAP migration notice](https://github.com/colmap/glomap)

Standalone project deprecated; functionality maintained in COLMAP.

[07 · COLMAP changelog](https://colmap.github.io/changelog.html)

Global mapper integrated in 4.0.0; newer backend changes may be development-only.

[08 · Open3D surface reconstruction](https://www.open3d.org/docs/release/tutorial/geometry/surface_reconstruction.html)

Normals, orientation, sample coverage and Poisson extrapolation.

[09 · Open3D package files](https://pypi.org/project/open3d/)

Published 0.20.0 macOS arm64 wheels, including CPython 3.12.

[10 · OpenMVS build requirements](https://github.com/cdcseacave/openMVS/blob/master/BUILD.md)

CPU-capable path with optional CUDA and significant native dependencies.

[11 · Manifold library](https://github.com/elalish/manifold)

Manifold input requirements, import errors and solid booleans.

[12 · trimesh collision API](https://trimesh.org/trimesh.collision.html)

FCL-backed collision manager.

[13 · MLX build and install](https://ml-explore.github.io/mlx/build/html/install.html)

Native Python / macOS requirements and distinction between wheels and source builds.

[14 · MLX custom Metal kernels](https://ml-explore.github.io/mlx/build/html/dev/custom_metal_kernels.html)

Python body strings, declared output names, templates, compilation and execution interface.

[15 · MuJoCo Python package](https://mujoco.readthedocs.io/en/stable/python.html)

Native library included in the package; Python bindings and rollout support.

[16 · MuJoCo ray API](https://mujoco.readthedocs.io/en/stable/APIreference/APIfunctions.html#ray-casting)

mj_ray and mj_multiRay; one origin with multiple directions is not a vectorized simulator.

[17 · MuJoCo collisions](https://mujoco.readthedocs.io/en/stable/computation/index.html#collision-detection)

Normal mesh collision uses convex hulls; primitive / convex decomposition alternatives.

[18 · Box3D repository](https://github.com/erincatto/box3d)

Portable C17, minimal core dependencies and build presets.

[19 · RLX README](https://github.com/noahfarr/rlx)

MLX-native rollouts and algorithms; bundled-environment throughput is not this workload.

[20 · RLX dependency declaration](https://github.com/noahfarr/rlx/blob/main/pyproject.toml)

Python requirement and transitive stack to assess before installing.

[21 · Stable-Baselines3 PPO](https://stable-baselines3.readthedocs.io/en/master/modules/ppo.html)

CPU guidance for non-CNN policies and vectorized environment options.

[22 · Polycam export / plan details](https://poly.cam/pricing/basic-plan)

Mesh export formats and capture-mode restrictions; no plan was purchased.

[23 · Metashape system requirements](https://www.agisoft.com/index.php?id=49)

Apple processor configurations and official acceleration description; no speed claim inferred.

[24 · OpenMVS develop usage guide](https://github.com/cdcseacave/openMVS/blob/develop/docs/wiki/Usage.md)

Describes native SfM, Mac arm64 packages and CPU SGM; exact tagged-release feature match remains unverified.

[25 · OpenMVS releases](https://github.com/cdcseacave/openMVS/releases)

Version history used to distinguish current development guidance from the tagged package.

[26 · Meshroom releases](https://github.com/alicevision/meshroom/releases)

No official macOS release; full reconstruction depends on supported NVIDIA hardware.

#### Research and review method

The entire supplied handoff was read, official documentation and project manifests were researched, and a separate GPT-6 Luna agent at max effort was asked to challenge the architecture and factual claims. Local read-only checks covered OS, architecture and tool paths. No external account, capture service or simulation system was changed.

The deliverable is this self-contained offline dashboard. External evidence links open only when clicked. Controls and calculations run locally; no telemetry, API calls or CDN assets are used.

## Appendix: original supplied team memo (historical, unvalidated)

The following is preserved verbatim from the supplied attachment. Several claims and code examples are corrected in the audit above. In particular, do not rely on its Mac CPU dense-COLMAP claim, sparse-Poisson room-mesh shortcut, automatic manifold repair assumption, standalone GLOMAP build advice, ray-kernel completeness or performance figures. Its installation commands were not executed. This appendix is background material, not a ready-to-run implementation plan.

---

You can do the whole thing as **Homebrew + `uv`/`pip` + CMake from Terminal**. You never open Xcode and you never touch RealityKit / Object Capture / PhotogrammetrySession.

Two honest limits, then the stack:

- The GPU still speaks Metal. That is the chip, not an “Apple kit.” You reach it only through **`pip install mlx`** and `mx.fast.metal_kernel(...)` in Python. MLX JITs the shader from a string at runtime. No `.xcodeproj`, no `xcrun metal` required.
- You need **Command Line Tools** (`xcode-select --install`) so `clang` and CMake exist. That is a compiler toolchain, not the Xcode IDE. Refuse the full Xcode.app.

Meshroom is a bad fit here: official builds are CUDA-centric and there is no real macOS GPU path. Skip it.

## Toolchain (one-time)

```bash
# compiler only, not Xcode.app
xcode-select --install

# package managers
/bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"
curl -LsSf https://astral.sh/uv/install.sh | sh

brew install colmap cmake ninja pkg-config
# optional later: glomap if you build from source

uv init simfarm && cd simfarm
uv python pin 3.12
uv add mlx numpy trimesh manifold3d pycolmap pillow tqdm
# physics / train when you get there
uv add mujoco
# rlx is GitHub: uv add "rlx @ git+https://github.com/noahfarr/rlx"
```

`brew install colmap` ships Apple Silicon bottles. No compile if the bottle matches your macOS.

Native arm64 Python matters. Check:

```bash
python -c "import platform; print(platform.processor())"
# must print: arm
```

## Pipeline with zero Apple frameworks

```
phone/drone JPGs
    → COLMAP / GLOMAP / pycolmap     (poses + sparse cloud)
    → Open3D Poisson or OpenMVS-CPU  (mesh)
    → trimesh + manifold3d           (repair, decimate, hulls)
    → world.spack                    (mmap pack)
    → mlx.fast.metal_kernel          (batched 64×64 rays)
    → Box3D or MuJoCo                (CPU first)
    → rlx / tiny PPO in MLX
```

### 1. Reconstruction — COLMAP CLI, not Object Capture

Classical photogrammetry on Mac is COLMAP. It is the thing every research pipeline already speaks.

```bash
# images/  →  sparse model
colmap automatic_reconstructor \
  --workspace_path ./work \
  --image_path ./images \
  --quality medium \
  --sparse 1 \
  --dense 0
```

`--dense 0` on purpose. Dense MVS is the slow, RAM-heavy part. For RL assets you want a **coarse watertight mesh**, not a 20-million-tri tourist scan.

Python equivalent if you want it scripted:

```python
# pycolmap is the bindings; same engine, no GUI
import pycolmap
pycolmap.extract_features(sift_options=..., database_path="db.db", image_path="images")
# then match + incremental_mapping — wrap in one function
```

**GLOMAP** is the faster global SfM sibling of COLMAP. Worth adding once the brew COLMAP path works; it is still the same image folder in, `cameras.bin`/`points3D.bin` out.

**OpenSfM** also officially lists macOS Apple Silicon conda locks if you prefer a Python-native SfM stack (OpenDroneMap family). Heavier than COLMAP for indoor rooms.

Dense mesh without NVIDIA:

| Option | Mac reality | Use |
|---|---|---|
| COLMAP automatic dense | CPU, slow, works | only if you have time |
| Open3D Poisson from the sparse/fused cloud | `pip`/`uv`, CPU, good enough | **default** |
| OpenMVS | CPU possible, bottles painful | later |
| 3DGS (`mlx3D` / `gsplat-mlx`) | pip + Metal via MLX | only if COLMAP mesh is garbage; then **extract a mesh and delete the splats** |

```python
import open3d as o3d
pcd = o3d.io.read_point_cloud("work/sparse/0/points.ply")
pcd.estimate_normals()
mesh, _ = o3d.geometry.TriangleMesh.create_from_point_cloud_poisson(pcd, depth=9)
mesh = mesh.simplify_quadric_decimation(target_number_of_triangles=8000)
o3d.io.write_triangle_mesh("room_raw.ply", mesh)
```

Install Open3D only if the wheel is arm64. If `uv add open3d` fights you, skip it and use `trimesh` + `manifold3d` on COLMAP’s sparse PLY plus a very coarse ball-pivot / alpha-shape. Ugly meshes are fine. His assets are not meant to be rendered normally.

### 2. Specialize — pure Python, this is the real product

```bash
uv add trimesh manifold3d rtree lxml
```

Per room:

1. Load PLY/OBJ with `trimesh`.
2. Repair with `manifold3d` (watertight booleans, the same kernel he uses via dingcad/ManifoldCAD).
3. Decimate to **2k–15k tris**.
4. Collision: `trimesh.collision` or a few AABB/capsules. Skip V-HACD until a robot needs contacts.
5. Build a simple BVH in numpy (`aabb_min`, `aabb_max`, `tri_idx`) — or use `trimesh.ray`.
6. Write `worlds/<hash>.spack` (numpy memmap or a flat binary).

Domain rand stays a 64-byte header: yaw, scale, albedo tint, which prop set. Geometry stays immutable and mmap’d.

### 3. Renderer — MLX Metal kernel from a Python string

This replaces RealityKit, SceneKit, and `xcrun metal`.

```python
import mlx.core as mx

RAY_SRC = r"""
    uint eid = thread_position_in_grid.z;
    uint px  = thread_position_in_grid.x;
    uint py  = thread_position_in_grid.y;
    // read camera[eid], walk BVH for world[eid], write depth[eid,py,px]
    out[eid * H * W + py * W + px] = t_hit;
"""

kernel = mx.fast.metal_kernel(
    name="batch_rays",
    input_names=["origins", "dirs", "bvh", "tris"],
    output_names=["depth"],
    source=RAY_SRC,
)

def render(origins, dirs, bvh, tris, H=64, W=64):
    N = origins.shape[0]
    return kernel(
        inputs=[origins, dirs, bvh, tris],
        output_shapes=[(N, H, W)],
        output_dtypes=[origins.dtype],
        grid=(W, H, N),
        threadgroup=(8, 8, 1),
    )[0]
```

That is the entire “Apple GPU integration.” MLX owns the device, compiles the body, writes an `mx.array`. No Swift, no Xcode, no metallib file.

Start even dumber: skip BVH, do `N` × 64 × 64 rays against **convex hulls only** (a few dozen planes per room). If that is not fast on an M2 Pro, a triangle BVH will not save you.

Debug viz: dump a PNG with `pillow`. Do not stand up a native window toolkit.

### 4. Physics — CMake or pip, still no Xcode

- **MuJoCo**: `uv add mujoco`. Official wheels, XML robots, CPU. Matches his Unitree playground experiments.
- **Box3D**: clone `erincatto/box3d`, `cmake -GNinja && ninja`. C17 + Neon. Their samples use sokol/Metal only for a demo window; the library itself does not need that. Call it from Python via a thin `ctypes`/`nanobind` wrapper later.
- Do not wait for Warp-on-Metal.

First milestone physics is a free-flyer camera or a single box. Contacts come after the ray kernel is under ~5 ms for 256 envs.

### 5. Train — MLX-native

```bash
uv add "rlx @ git+https://github.com/noahfarr/rlx"
```

RLX is CleanRL-style, envs and learner on MLX, `mx.compile`. Swap their toy env for `step()` that calls your kernel. PufferLib is optional and its fastest Metal backend wants a newer OS; do not block on it.

## What you are allowed to use vs what you skip

| Use | Skip |
|---|---|
| Homebrew COLMAP, pycolmap, GLOMAP | RealityKit, PhotogrammetrySession, Object Capture |
| `uv add mlx` + `metal_kernel` | Xcode.app, `.xcodeproj`, SwiftUI |
| Command Line Tools (`clang`) | Apple sample apps, Reality Composer Pro |
| trimesh, manifold3d, Open3D | Meshroom official CUDA builds |
| MuJoCo wheels, Box3D via CMake | Isaac, Warp, PhysX |
| pillow / viser-optional | SceneKit / MetalKit windows |

## Layout to create tonight

```
simfarm/
  images/<scene>/
  work/<scene>/           # colmap workspace
  worlds/<hash>.spack
  src/
    reconstruct.py        # folder of jpgs → ply
    specialize.py         # ply → spack
    render_mlx.py         # metal_kernel
    env.py                # reset/step
    train.py              # rlx or 200-line PPO
  scripts/run_scene.sh
```

```bash
# scripts/run_scene.sh
colmap automatic_reconstructor --workspace_path work/$1 --image_path images/$1 --sparse 1 --dense 0
uv run python src/specialize.py work/$1/sparse/0 worlds/$1.spack
uv run python src/train.py --worlds worlds/$1.spack --batch 256 --res 64
```

That is the “Jenkinsify” line he mentioned, without Jenkins and without Apple’s photogrammetry API.

## Realistic M2 Pro 32 GB targets with this stack

- Reconstruct a room: 10–40 minutes on CPU COLMAP at medium quality, not minutes-like Object Capture.
- Live batch: 256, then 512. 1024 if the mesh is tiny.
- Obs: 64×64 depth + 1 semantic channel.
- SPS: tens of thousands if physics is cheap and the kernel stays on-device.

The project is now a normal Unix research repo. The only Apple-specific line of code you should ever write is the body string inside `mx.fast.metal_kernel`. Everything else is COLMAP, numpy, and CMake.
