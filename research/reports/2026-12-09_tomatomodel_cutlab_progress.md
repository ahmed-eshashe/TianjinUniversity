# CutLab progress from the first blade trials to a tomato-shaped cut

9 December 2026 · Asia/Shanghai

[Open the experiment and figure index](cutlab_experiments.md).

**CutLab has cut two homogeneous tomato-shaped samples in standalone simulation.** The latest was a dimpled sample with 22,250 material points. In a separate block experiment, four cuts produced five pieces that could move independently. The solver also let a pair of cut faces touch again while preserving their cut history. These results establish what the standalone fixtures can do. Tomato tissue calibration, force convergence, robot coupling, reset, and end-to-end reinforcement learning (RL) measurements remain open. [Current roadmap](../planning/cutlab_roadmap.md) · [Run evidence and provenance](assets/2026-12-09_tomatomodel_cutlab/README.md)

## What the solver does

A material point carries mass, position, velocity and a record of how its neighborhood has stretched or compressed. CutLab uses the total Lagrangian material point method (TLMPM). The solver calculates each point's neighbors on a grid built from the **starting shape**, then uses those neighbors to exchange forces and momentum as the material deforms. This lets us follow the same points from the uncut object through the final pieces. [BladeMaster v2, §§III-A–B](https://arxiv.org/html/2609.27342v2#S3.SS2) · [TLMPM reference](https://doi.org/10.1016/j.cma.2019.112783)

When the blade moves, the solver calculates contact from the blade's geometry and tracks work done along its direction of advance. The capped prototype limits the work applied at threshold crossing. A separate cut-side code records which side of each cut a point belongs to. Compatible points share grid motion, and points on conflicting sides stop transferring motion directly through the grid. A contact calculation lets exposed faces push and slide against each other afterward. These operations give us three checks. Does the blade do work? Do the pieces separate? Can they touch again without reconnecting? [BladeMaster v2, §§III-C–E](https://arxiv.org/html/2609.27342v2#S3.SS3) · [Cut and recontact records](assets/2026-12-09_tomatomodel_cutlab/README.md#incision-and-contact)

```mermaid
flowchart TD
    A["Prescribed blade motion, board and material state"] --> B["Find contact and accumulate cutting work"]
    B --> C["Store the side of each cut on material points"]
    C --> D["Transfer motion through compatible grid fields"]
    D --> E["Compute deformation and contact between cut pieces"]
    E --> F["Record blade reaction, motion and piece count"]
    F -.-> G["Future robot check applies the reaction"]
```

## M0–M3 · From a cube to a stable cut in selected fixtures

The [5 December checkpoint](2026-12-05_tomatomodel_cutlab_progress.md) established the reference-grid components and the 26-case prescribed-separation study. In the latter, we assigned the cut before running the test. This isolated whether the stored labels correctly let a full split move independently while an intact bridge could still transmit load. The uncut vibrating-bar comparison against Figure 11 remains preliminary. The measured locations differ and the matched time-step, grid-size, shape and energy checks are still open. [Figure 11 comparison](2026-12-03_cutlab_3d_benchmark_comparison.md)

The original rectangular blade failed finer 1,728-point tests in both threshold modes. The solver stopped at a nonpositive deformation determinant, written as $J = \det F$. A positive $J$ means a small piece of material keeps its orientation as it changes volume. When $J$ becomes zero or negative, that piece has collapsed or inverted, so the simulation stops. We added a beveled blade and kept the failed rectangular trials as controls. The bevel changes the surface normals used to calculate the contact impulse. Later fixtures using that geometry completed selected cuts. It still left a sparse, regularly aligned failure to diagnose. [Rectangular-blade failure](2026-12-05_tomatomodel_cutlab_progress.md#where-the-finer-case-stops) · [Beveled replay](assets/2026-12-09_tomatomodel_cutlab/regular_a_replay.json)

### GPU validation and the remaining force problem

NumPy is the CPU reference. Warp runs explicitly ported computations on CUDA, NVIDIA's GPU computing platform. The isolated Warp 1.16 implementation keeps its prescribed cutting state on the GPU between substeps. Its saved validation includes **115 CUDA component tests** and **24 completed comparisons** to NumPy, of which 18 use earlier archived trajectories. In a single matched capped cut with 5,832 points (configuration B, jitter seed 42), the recorded launcher took 171.32 s on NumPy and 5.90 s with warm CUDA kernels. Both timings include diagnostics and file output, with one CPU BLAS thread. The separate in-tree Warp 1.20 experiment series produced the later contact, compact-grid and tomato fixtures. The timing applies to the isolated single-cut comparison. [CUDA validation and timing](assets/2026-12-09_tomatomodel_cutlab/separate_cuda_validation.json)

In the 729-point regular configuration A, a later matched NumPy replay reproduced the large contact spike and inversion seen on CUDA. Both reported about 698 N around the spike. In full-step mode, NumPy first inverted at step 839 and CUDA at step 840 in that replay. In capped mode both inverted at step 840, with different deformation states. A separate earlier CUDA attempt stopped at step 841 in full-step mode. The shared failure makes it important to investigate the model and discretization as well as the GPU implementation. The blade centreline can select between nearly tied faces, and the cause of the force spike remains unresolved. Comparing B and C with the same 5,832 points but different grid spacing gave a 90.2% relative force-history difference in the regular capped case, using C's force history as the denominator. [Matched replay](assets/2026-12-09_tomatomodel_cutlab/regular_a_replay.json) · [Force sensitivity](assets/2026-12-09_tomatomodel_cutlab/force_sensitivity.json)

The PIC discussion identified another testable question. CutLab advances positions with Particle-in-Cell (PIC) velocity from the grid and stores a blend with Fluid-Implicit Particle (FLIP) velocity, which preserves more of the particle's prior motion. Using different velocities to predict contact and to advance the particle can affect the next overlap. A saved-state lateral replacement reduced the peak contact impulse per unit mass from 17.45 to 7.57 m/s in one difficult case. A later 25 µs trajectory of that variant failed. The saved-state result motivates a diagnosis of the full trajectory before any change to the baseline. [Single-step control](assets/2026-12-09_tomatomodel_cutlab/contact_saved_state.json) · [Trajectory comparison](assets/2026-12-09_tomatomodel_cutlab/contact_trajectory.json)

The M3.13 and M3.14 fixtures checked that the material stayed in two pieces after the knife withdrew and tested movement of one piece. The six original-parameter full-incision trials cover 13,824 and 46,656 points and three blade offsets. In one controlled movement test, moving one piece by 10 mm left the other at roundoff-scale displacement with persistent labels. Removing the grid separation in the control pulled the other piece roughly 5 mm. Two additional trials used BladeMaster's banana cutting-work settings and reported zero points completing the work threshold despite two connected components by the topology check. The topology count and threshold-completion count answer different questions. These are local tests using the prescribed blade; they leave force accuracy and the published banana benchmark open. [Full incision](assets/2026-12-09_tomatomodel_cutlab/block_incision.json) · [Independent motion](assets/2026-12-09_tomatomodel_cutlab/block_independent_motion.json) · [Banana-parameter control](assets/2026-12-09_tomatomodel_cutlab/banana_parameter_control.json)

## M4–M5 · Recontact, friction and repeated cuts

Cut faces that have separated should still push on each other when they meet. We checked that first in isolated recontact, then added friction to test resistance to sliding. The blade–material and board–material interfaces have their own friction implementations. A 0.1 m/s board slide finished at 0.0061 m/s with board friction and at 0.1 m/s with friction off. The recorded horizontal impulse opposed sliding. These are checks of the CutLab contact implementations at the recorded settings. The combined fixture shows blade and material contact active in the same substeps, with the prescribed blade's force measured from the applied contact impulses. [Contact and friction records](assets/2026-12-09_tomatomodel_cutlab/README.md#incision-and-contact) · [Board slide](assets/2026-12-09_tomatomodel_cutlab/board_friction_slide.json)

The first parallel-cut trials had both invalid-state failures and a valid trajectory that produced only two pieces. A piece can shift after the first cut. Subsequent fixtures repositioned the second blade path using the settled piece position and added board friction in separately recorded runs. Three tested parallel-cut cases then produced three pieces, and three intersecting-cut cases produced four. The original failures remain useful controls for sensitivity to the starting placement and intermediate motion. [Parallel, gravity and repositioning trials](assets/2026-12-09_tomatomodel_cutlab/README.md#repeated-cuts-and-compact-storage)

After four ordered cuts in the later 13,824-point block, the five pieces passed separate 5 mm movement probes. Bringing a pair from the fourth cut back together reduced maximum sampled proxy overlap from **2.475 mm** with contact disabled to **0.0212 mm** with it enabled, a reduction of 99.14% in the saved fixture. The final relative closing speed fell from 0.200 to 0.000950 m/s. Cut history was preserved in both controls. Each contact proxy is a sphere around a material point. This measurement describes the overlap sampled at 1 ms intervals between those spheres. [Four-cut sequence](assets/2026-12-09_tomatomodel_cutlab/four_cuts.json) · [Independence and contact measurements](assets/2026-12-09_tomatomodel_cutlab/four_cut_validation.json)

![Controlled recontact of two pieces from the fourth cut showing proxy overlap and approach speed with contact enabled and disabled](assets/2026-12-09_tomatomodel_cutlab/fourth_cut_recontact.png)

### Compact storage and repeatability

A point can remain unassigned or lie on either side of each cut. Four cuts therefore allow $3^4 = 81$ possible codes. The local allocator finds the codes present anywhere in the material and allocates a grid field for each occupied code. Each such field still has storage across the grid. The recorded two-cut comparisons averaged about 5.4 allocated fields out of nine possible codes. The four-cut run allocated at most 11 fields out of 81. These counts describe field allocation. Peak allocated GPU memory and sustained end-to-end speed still need direct measurement. [Compact-grid comparison](assets/2026-12-09_tomatomodel_cutlab/compact_comparison.json) · [Four-cut diagnostic cross-check](assets/2026-12-09_tomatomodel_cutlab/saved_state_checks.json) · [BladeMaster v2, §IV-D](https://arxiv.org/html/2609.27342v2#S4.SS4)

| Recorded repeat comparison | Largest position gap | Second-cut peak-force difference |
| --- | ---: | ---: |
| Dense solver versus its repeat | 0.102 mm | 3.89% |
| Compact solver versus its repeat | 0.512 mm | 7.22% |
| Dense versus compact, original pair | 0.153 mm | 3.21% |
| Dense versus compact, repeated pair | 0.477 mm | 6.86% |

Each comparison reported the same physical pieces, with three differing particle codes. The comparison file for the original pair and the separate three-case parity table report different position metrics. Keep them in their respective records. A plausible contributor is the order in which parallel GPU threads add terms in floating point. The source and size of the observed variation still need controlled repeats and a numerical tolerance linked to the force signal the robot will receive. [Repeat comparison](assets/2026-12-09_tomatomodel_cutlab/dense_compact_repeat.json) · [Dense and compact parity checks](assets/2026-12-09_tomatomodel_cutlab/compact_comparison.json)

## M6 · First tomato-shaped cut fixtures

Both fixtures sample a single material at 1,000 kg/m³. The first uses a smooth ellipsoid. The second keeps a nominal 60 mm diameter and adds axisymmetric dips at the stem and blossom ends. Both use a prescribed blade descending at 0.2 m/s in a standalone CutLab environment. An offline cross-check of the saved snapshots confirmed the component counts, mass accounting and finite diagnostic histories with positive recorded $J$. [Ellipsoid geometry](assets/2026-12-09_tomatomodel_cutlab/ellipsoid_geometry.json) · [Dimpled geometry](assets/2026-12-09_tomatomodel_cutlab/dimpled_geometry.json) · [Saved-state cross-check](assets/2026-12-09_tomatomodel_cutlab/saved_state_checks.json)

| Saved fixture | Material points | Grid spacing | Sampled mass | Mass in each piece | Peak vertical reaction |
| --- | ---: | ---: | ---: | --- | ---: |
| M6.1 · Smooth ellipsoid | 6,640 | 2.500 mm | 103.75 g | 51.875 g and 51.875 g | 1.845 N |
| M6.2 · Dimpled ellipsoid | 22,250 | 1.667 mm | 103.01 g | 51.500 g and 51.509 g | 1.462 N |

The force is the largest absolute 1 ms mean of the simulated vertical blade reaction during descent. The M6.2 geometry check also sampled three resolutions. Its sampled volume at the cutting resolution was 0.072% above the volume of the defined shape. That checks sampling of the mathematical geometry. Shape and resolution both changed between the two cutting fixtures, so their force peaks cannot isolate a shape effect. The solver still uses engineering inputs for elasticity, fracture work and friction. Skin, flesh and seed-chamber mechanics and their effects on forces are next. [M6.1 cutting summary](assets/2026-12-09_tomatomodel_cutlab/ellipsoid_cut.json) · [M6.2 cutting summary](assets/2026-12-09_tomatomodel_cutlab/dimpled_cut.json)

![Dimpled CutLab fixture before and after the center cut with its recorded vertical reaction trace](assets/2026-12-09_tomatomodel_cutlab/dimpled_cut.png)

## What remains before robot coupling and RL

1. **Qualify the uncut reference and the force signal.** Match the Figure 11 probe locations and separate time-step effects from grid effects. Use the recorded A failure and repeat comparisons to check how contact, sampling and parallel accumulation affect deformation, impulse, force history and repeatability.
2. **Develop the tomato tissue model.** Compare the homogeneous controls with an explicit skin and flesh representation. Trace input values to measurements, then reserve separate compression, puncture and cutting cases for validation. Check mass and tissue placement before comparing separation and force under time and grid refinement.
3. **Test two-way tool and hand interaction.** Exchange tool and finger pose and velocity with the robot simulator, and apply CutLab's net force and torque to the appropriate robot bodies. Check signs, torque origins, time alignment, energy and impulse exchange, and the robot, hand, tool, board and material collisions. The current blade follows a prescribed path.
4. **Verify repeatable resets and full-loop cost.** Clear cut codes, per-cut work, friction history and material and robot state together. Measure valid environment steps per second, peak memory and repeatable RL results against baselines on the laptop. The isolated CUDA timing is an early material-step result. Paper 1 evaluates the environment in simulation. [Roadmap and verification criteria](../planning/cutlab_roadmap.md)

**Software check on 9 December.** The existing component suite passed **208 tests** with CUDA hidden. This run covers the NumPy components and Warp CPU stencil check. The experiment records above come from the saved CUDA runs and the offline inspection of their outputs. [Test receipt and source hashes](assets/2026-12-09_tomatomodel_cutlab/component_tests.json)
