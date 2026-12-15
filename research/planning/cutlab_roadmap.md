# CutLab roadmap and verification checkpoint

Updated 15 December 2026.

The [experiment and figure index](../reports/cutlab_experiments.md) links each documented experiment to its saved results and plots.

The current checkpoint is **M6.4-D**, gel-compressibility screening on the existing lumped-mass GPU solver. Anatomy, heterogeneous elasticity and the first four material screens have saved evidence. The next experiment, **M6.4-E**, starts by checking which surface points approach their cutting-work thresholds. Force convergence and post-cut motion remain open. [Progress report](../reports/2026-12-15_tomatomodel_cutlab_progress.md) · [Structured checkpoint](../../research_state/cutlab_checkpoint.yaml)

| Stage | Current evidence | What remains |
| --- | --- | --- |
| M0 · Reference grid and transfer | Foundation checks and 208-test CPU component suite. | Carry forward mass, momentum and interpolation checks. |
| M1 · Uncut elastic solver | Preliminary Figure 11 overlay from three saved trajectories. | Match probes and separate time-step and grid effects. Account for shape, support impulse and energy. |
| M2 · Prescribed separation | 26-case loaded-block study, including six full-split controls. | Quantify intact-bridge response before using it predictively. |
| M3 · Moving blade | Selected prescribed-bevel cuts preserve separation after withdrawal. Saved rectangular and sparse regular-A cases expose contact failures. | Verify force and work across clocks, grids, sampling and tool placements. |
| M4 · Recontact and reaction | Cut faces recontact and slide on standalone fixtures. The blade, board and material contact have friction controls. | Apply the measured reaction to a responsive simulated tool and check impulse, torque and energy. |
| M5 · Repeated cuts, resets and cost | Four ordered cuts into five independently moving pieces, with contact and compact-grid controls. | Explain repeatability and post-cut motion. Verify partial and repeated cuts on the tissue model. Exercise integrated reset and measure memory and cost. |
| M6 · Tomato geometry and material | M6.1–2 homogeneous shapes, M6.3 anatomy, M6.4 tissue-property screens A–D. | Complete E–H, including independent force evidence and numerical verification. |
| M7 · Simulated robot coupling | Standalone prescribed-tool reaction diagnostics. | Test two-way force and motion exchange, collision coverage, time alignment, observations, resets and whole-loop cost before training. |

## M6.4 experimental sequence

| Stage | Status | Evidence or next check |
| --- | --- | --- |
| A · Local surface refinement | Scoped screen complete | Mixed-size contact controls pass. Increased sampling changed the early peak little and took longer in the matched pair. |
| B · Thin biological skin | Scoped screen complete | Same 64,532-point geometry in both cases. The explicit 0.21 mm skin and effective band gave similar global curves on the 6 mm grid. |
| C · Surface-band stiffness | Scoped screen complete | 5.091 MPa moved the early peak forward and increased it in this fixture. This value served as a fixed D input. |
| D · Gel compressibility | Scoped screen complete | Three 25 µs runs compare Poisson ratios 0.30, 0.40 and 0.45. Lower local volume variation comes with higher interior force and sideways motion. The 0.40 candidate remains provisional. |
| E · Intermediate surface cutting-work threshold | Next | Audit local work accumulated and completed fractions. Choose a controlled screen whose thresholds are active. Keep label assignment and work completion separate. |
| F · Anatomy and cutting plane | Planned | Compare planes through gel chambers and septa with matched tool orientation, reference grid and sampling. |
| G · Combined validation | Planned | Compare against matched, held-out cutting and compression evidence at additional speeds and paths. |
| H · Pre-Isaac numerical and performance checks | Open | Evaluate force convergence, post-cut torque, grid placement, contact capacity, dense/compact repeatability, partial and multiple cuts and runtime. |

[Material screening evidence](../reports/assets/2026-12-15_tomatomodel_cutlab/README.md#material-screening-a-to-d)

## Open elastic verification

1. Record the closest material point and a validated estimate of the bottom corner during the same 30³ run. Set tolerances using reference precision and probe sensitivity.
2. Refine time at fixed grid spacing. Then compare grids at the same location and account for damping from repeated velocity transfers.
3. Compare deformation from measured point motion with stored deformation and account for support impulses and the energy budget.
4. Retain the prescribed-cut controls for loaded bridges and fully separated pieces. Verify momentum and sensitivity to time and grid changes.

The M2 fixtures assign labels up front and use fixed-corotated elasticity. The published bar comparison uses Neo-Hookean elasticity and a top roller. [Figure 11 comparison](../reports/2026-12-03_cutlab_3d_benchmark_comparison.md) · [Prescribed-cut records](../reports/assets/2026-12-05_tomatomodel_cutlab/README.md#component-checks-and-prescribed-separation)

## Checks before integration

1. **Check the force signal and motion.** Use saved invalid states and reliable reference cases to bound variation in force, work, deformation, overlap and toppling. Use shared physical time windows and comparable sampling when checking dense versus compact execution. Keep the consistent-mass prototype and the original GPU path as explicitly identified experiments.
2. **Close tissue validation.** Compare different tissue regions and the homogeneous baselines. Record material provenance, parameter uncertainty and matching between the reference knife motion and the physical measurement. Check the validity and repeatability of the selected time step.
3. **Qualify the two-way robot experiment.** Verify the force and torque reference frame, sign and point of application. Check clock and collision coverage, energy and momentum exchange, observation timing and integrated reset.
4. **Measure full-loop throughput at a fixed task and accuracy.** Compare valid transitions, memory and wall time to an evaluation target on an 8 GB laptop GPU. Keep the standalone timings as component evidence. Paper 1 evaluates the environment in simulation. The holding reference has separate qualification.

Record published equations, code mapping and comparison criteria for future numerical changes. Use the project approval gates for new physics, reward or training changes. [TLMPM reference](https://doi.org/10.1016/j.cma.2019.112783) · [BladeMaster v2](https://arxiv.org/html/2609.27342v2#S3)
