# CutLab roadmap and verification checkpoint

Updated 3 December 2026.

CutLab is the standalone material solver for the simulation-only cutting study. Its uncut elastic benchmark now has three saved trajectories compared with de Vaucorbeil et al.'s Figure 11. The 27,000-point β = 0.99 run has a 7.5 mm RMS displacement gap to the corresponding published linear trace. The local component suite passed 129 tests, including fixtures with preset split labels. [Benchmark comparison](../reports/2026-12-03_cutlab_3d_benchmark_comparison.md) · [Test receipt](../reports/assets/2026-12-03_cutlab_3d_benchmark/component_tests.json)

| Stage | Status | Evidence needed |
| --- | --- | --- |
| M0 · Reference grid and transfer | Foundation checks completed | Carry the tested mass, momentum and interpolation checks into later stages. |
| M1 · Uncut elastic solver | Figure 11 overlay complete, verification open | Match the measurement point. Check shape, momentum and energy. Establish sensitivity to time step and grid spacing. |
| M2 · Prescribed separation | Prototype passed small fixtures | Compare uncut, partial-cut and fully separated versions of the same loaded block. Check the intact bridge, independent motion, impulse balance and refinement. |
| M3 · Moving blade | Planned | Verify a near miss, a shallow pass and a full pass. Check where labels are assigned and account for blade resistance and work. |
| M4 · Recontact and tool reaction | Planned | Separated surfaces can touch, slide and part again. Check contact impulses, torque and energy with a responsive simulated tool. |
| M5 · Repeated cuts, resets and cost | Planned | Preserve prior cuts across further cuts. Verify reset clears history. Measure runtime and memory for valid transitions. |
| M6 · Tomato geometry and material calibration | Planned | Verify a curved model, compare uniform and skin/flesh models, and evaluate the response on separate compression, puncture and cutting measurements. |
| M7 · Simulated robot coupling | Planned | Exchange motion and reaction forces with the robot simulator. Verify collision coverage, timing, resets and total cost before assessing RL readiness. |

## M1 to M2

1. Record the closest material point and a validated estimate of the bottom corner during the same 30³ run. Set tolerances for displacement and timing using the reference precision and sensitivity of the measurement.
2. Refine time at fixed grid spacing. Then compare grids at the same measurement location with time-step effects controlled. Record the number of velocity transfers and explain the stronger damping in the local pure PIC run.
3. Compare deformation calculated from particle positions with the stored deformation. Record support impulses and account for gravity, elastic energy, kinetic energy and numerical dissipation.
4. Use the verified elastic baseline for the uncut, partial and full split controls. In the partial case the intact bridge should transmit load. In the full split the regions should move independently while their faces are apart. Check both grid transfers, total mass and the balance of applied impulses before moving to M3.

The existing M2 fixtures prescribe labels up front and use fixed-corotated elasticity. They test the software's coupling rules on small cases. The published bar comparison uses Neo-Hookean elasticity and a top roller. [Fixture coverage and benchmark record](../reports/assets/2026-12-03_cutlab_3d_benchmark/README.md)

For changes to these methods, record the published equations, their mapping to code, and independently justified comparison criteria before running new cases. Keep the validated reference and use the project approval gates for parameter changes. [TLMPM source](https://doi.org/10.1016/j.cma.2019.112783) · [BladeMaster v2](https://arxiv.org/html/2609.27342v2#S3)
