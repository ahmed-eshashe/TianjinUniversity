# CutLab roadmap and verification checkpoint

Updated 9 December 2026.

CutLab now supports controlled full cuts, cut-face contact, four ordered cuts of a block, and single cuts of two homogeneous tomato-shaped fixtures. The 22,250-point dimpled sample is the latest verified standalone checkpoint. M6.3 starts with tissue representation and parameter provenance. M1 benchmark verification and force repeatability remain open alongside it. [Progress report](../reports/2026-12-09_tomatomodel_cutlab_progress.md) · [Structured checkpoint](../../research_state/cutlab_checkpoint.yaml)

| Stage | Current evidence | What remains |
| --- | --- | --- |
| M0 · Reference grid and transfer | Foundation checks and 208-test CPU component suite. | Carry the tested mass, momentum and interpolation checks forward. |
| M1 · Uncut elastic solver | Preliminary Figure 11 overlay from three saved trajectories. | Match physical probes. Separate time-step and grid-spacing effects. Account for shape, support impulse and energy. |
| M2 · Prescribed separation | 26-case loaded-block study, including six full-split controls. | Quantify intact-bridge response before treating it as predictive. |
| M3 · Moving blade | Prescribed bevel cuts and post-withdrawal independence in selected fixtures. Earlier rectangular failures and the regular-A NumPy/CUDA failure are preserved. | Diagnose the contact spike and verify force and work across timesteps, grid spacing and sampling. |
| M4 · Recontact and reaction | Separated block faces recontact and slide. Recorded blade and material friction work in scoped tests, with combined contact and a prescribed blade. | Apply reaction forces and torque to a responsive simulated tool. Check transmission and energy. |
| M5 · Repeated cuts, resets and cost | Parallel and intersecting cuts, four ordered cuts into five pieces, independent motion and isolated recontact. Compact storage tested. | Explain dense/compact repeat variation and establish tolerances before coupling. Exercise complete reset and profile GPU memory and loop time. |
| M6 · Tomato geometry and material | M6.1 smooth and M6.2 dimpled homogeneous samples each separate into two pieces. | M6.3 tissue regions, material provenance and calibration. Use separate compression, puncture and cutting cases for validation. |
| M7 · Simulated robot coupling | Standalone force and torque diagnostics available for a prescribed blade. | Verify pose and velocity exchange, reaction wrench, collisions, clocks, observations, reset and complete-loop cost. Establish readiness before training. |

## Open elastic verification

1. Record the closest material point and a validated estimate of the bottom corner during the same 30³ run. Set tolerances for displacement and timing using reference precision and probe sensitivity.
2. Refine time at fixed grid spacing. Then compare grids at the same measurement location. Record velocity transfers and explain the higher damping observed with pure PIC.
3. Compare deformation from particle positions with stored deformation. Account for support impulses, gravity, elastic and kinetic energy, and numerical dissipation.
4. Keep the prescribed-cut controls for loaded bridge behavior and the independence of fully separated regions. Track momentum balance and time/grid sensitivity.

The M2 fixtures assign labels up front and use fixed-corotated elasticity. The published bar comparison uses Neo-Hookean elasticity and a top roller. [Figure 11 comparison](../reports/2026-12-03_cutlab_3d_benchmark_comparison.md) · [Prescribed-cut records](../reports/assets/2026-12-05_tomatomodel_cutlab/README.md#component-checks-and-prescribed-separation)

## Checks before integration

1. **Investigate the force signal using saved controls.** Keep the failed rectangular and sparse beveled runs. Compare material state, proxy overlap, work, interval-averaged force and torque, and post-withdrawal independence. Refine the time step, grid and particle sampling with other changes held fixed. Run repeated dense and compact cases and track the first changes in contact, work and cut labels. [Force and repeat evidence](../reports/2026-12-09_tomatomodel_cutlab_progress.md#gpu-validation-and-the-remaining-force-problem)
2. **Use M6.1 and M6.2 as geometry and cutting controls for M6.3.** Check the locations and mass fractions of tissue regions while retaining the homogeneous model as the comparison. Record the source, units and uncertainty of each proposed property before calibration and separate validation.
3. **Qualify the coupled robot experiment.** Start with a controlled pose and wrench exchange, including the reaction's sign, reference point, clock and balance. Verify collision coverage and an integrated reset of particle, grid, cut, friction and robot state before analyzing policy performance.
4. **Profile Paper 1 on the full simulation loop.** Measure valid transitions, peak memory, and wall time to a matched evaluation target on one 8 GB laptop GPU. Document physics tolerances and robot/control/RL workload with each comparison. [Standalone timing and its scope](../reports/2026-12-09_tomatomodel_cutlab_progress.md#gpu-validation-and-the-remaining-force-problem)

For changes to these methods, record the published equations, their mapping to code, and independently justified comparison criteria. Carry forward the validated NumPy reference and the project's approval gates for parameter changes. Paper 1 remains simulation-only. The earlier holding qualification and the current standalone cutting evidence track separate environments. [TLMPM source](https://doi.org/10.1016/j.cma.2019.112783) · [BladeMaster v2](https://arxiv.org/html/2609.27342v2#S3)
