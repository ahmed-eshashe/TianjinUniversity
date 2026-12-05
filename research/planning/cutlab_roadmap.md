# CutLab roadmap and verification checkpoint

Updated 5 December 2026.

CutLab is the standalone material solver for the simulation-only cutting study. The current suite passed 195 component tests. The 26-case prescribed-separation study and 22 coarse moving-blade pairs are recorded. Both rectangular-blade modes stop on invalid deformation in the finer 1,728-point case. A beveled collider is the next proposed control. The M1 Figure 11 comparison remains open for matched-probe refinement. [Progress report](../reports/2026-12-05_tomatomodel_cutlab_progress.md) · [Structured checkpoint](../../research_state/cutlab_checkpoint.yaml)

| Stage | Status | Evidence needed |
| --- | --- | --- |
| M0 · Reference grid and transfer | Foundation checks completed | Carry the tested mass, momentum and interpolation checks into later stages. |
| M1 · Uncut elastic solver | Figure 11 overlay complete, verification open | Match the measurement point. Check shape, momentum and energy. Establish sensitivity to time step and grid spacing. |
| M2 · Prescribed separation | 26-case block study complete in scope | Use the no-transfer and intact-bridge controls. Quantify partial-cut response and indirect coupling before treating it as predictive. |
| M3 · Moving blade | Prescribed-motion prototype with finer contact failure | Compare bevel geometry against the rectangular baseline. Verify forces, stable cut and withdrawal, and persistent independent motion. |
| M4 · Recontact and tool reaction | Prescribed-tool reaction available | Separated surfaces can touch, slide and part again. Check contact impulses, torque and energy with a responsive simulated tool. |
| M5 · Repeated cuts, resets and cost | Planned | Preserve prior cuts across further cuts. Verify reset clears history. Measure runtime and memory for valid transitions. |
| M6 · Tomato geometry and material calibration | Planned | Verify a curved model, compare uniform and skin/flesh models, and evaluate the response on separate compression, puncture and cutting measurements. |
| M7 · Simulated robot coupling | Planned | Exchange motion and reaction forces with the robot simulator. Verify collision coverage, timing, resets and total cost before assessing RL readiness. |

## Open elastic verification

1. Record the closest material point and a validated estimate of the bottom corner during the same 30³ run. Set tolerances for displacement and timing using the reference precision and sensitivity of the measurement.
2. Refine time at fixed grid spacing. Then compare grids at the same measurement location with time-step effects controlled. Record the number of velocity transfers and explain the stronger damping in the local pure PIC run.
3. Compare deformation calculated from particle positions with the stored deformation. Record support impulses and account for gravity, elastic energy, kinetic energy and numerical dissipation.
4. Use the saved prescribed-cut controls to check loaded bridge behavior and independence of fully separated regions. Keep momentum balance and time/grid sensitivity visible in comparisons.

The existing M2 fixtures prescribe labels up front and use fixed-corotated elasticity. The published bar comparison uses Neo-Hookean elasticity and a top roller. [Figure 11 comparison](../reports/2026-12-03_cutlab_3d_benchmark_comparison.md) · [Prescribed-cut records](../reports/assets/2026-12-05_tomatomodel_cutlab/README.md#component-checks-and-prescribed-separation)

## Moving-blade verification before integration

1. Keep the original rectangular result and the failed leading-face release as controls. Check the proposed separate bevel collider’s closest point, normal and gap before comparing both threshold modes on the finer cube.
2. Compare material state, centre penetration, directional work, interval-averaged reaction force and torque, and physical separation after withdrawal. Resolve the contact failure before choosing a work-threshold mode.
3. Extend the validated cases to recontact, a responsive tool, repeated cuts and reset. Then calibrate tomato material and verify two-way robot coupling.
4. For Paper 1, measure complete-loop speed, peak memory and repeated training outcomes on one 8 GB laptop GPU at matched physics and task quality. This remains the proposed evaluation. [Contact evidence](../reports/assets/2026-12-05_tomatomodel_cutlab/README.md#instability-at-finer-resolution)

For changes to these methods, record the published equations, their mapping to code, and independently justified comparison criteria before running new cases. Keep the validated reference and use the project approval gates for parameter changes. [TLMPM source](https://doi.org/10.1016/j.cma.2019.112783) · [BladeMaster v2](https://arxiv.org/html/2609.27342v2#S3)
