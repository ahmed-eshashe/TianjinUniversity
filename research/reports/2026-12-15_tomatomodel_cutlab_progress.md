# CutLab progress from tomato anatomy to material screening

15 December 2026 · Asia/Shanghai

[Open the experiment and figure index](cutlab_experiments.md).

**CutLab now cuts a 30,520-point tomato with distinct flesh, gel and surface properties.** The current checkpoint is **M6.4-D**, the end of the gel-compressibility screen. Across the saved M6.4-A–D tests, the reference knife followed a prescribed path and the solver recorded force, deformation and persistent cut sides. The stronger surface candidate changed the early force peak. Making the gel less compressible reduced local volume changes while increasing resistance deeper in the cut. The next step is **M6.4-E**, evaluating whether a surface cutting-work threshold is active before interpreting its effect on force. [Current roadmap](../planning/cutlab_roadmap.md) · [Evidence and provenance](assets/2026-12-15_tomatomodel_cutlab/README.md)

The [9 December checkpoint](2026-12-09_tomatomodel_cutlab_progress.md) covers the reference solver, the original CUDA comparisons, cut-face friction, four ordered cuts into five pieces, and the smooth and dimpled homogeneous tomatoes. This update starts from the dimpled shape.

## M6.3 · From a shape to tissue regions

The anatomy preprocessor labels the outer flesh, the walls between compartments (septa), the central core and the gel-filled chambers (locules). It preserves the reference shape, particle mass and volume. At the 22,250-point geometry resolution, the idealized three-locule model assigned about 61.0% of volume to flesh and septa, 3.0% to the core and 36.0% to gel. The geometry comparison covers three resolutions. These are proportions of the modeled shape. [Anatomy receipt](assets/2026-12-15_tomatomodel_cutlab/anatomy_geometry.json)

The first heterogeneous material run reused the geometry and assigned 786 kPa Young's modulus to the flesh, septa and core and 86 kPa to the gel. Young's modulus describes stiffness in an elastic test. The solver uses a distinct elastic parameter field for each point. Gel is represented as an elastic material, and the shared flesh/septa/core stiffness is an explicit assumption. In the matched 25 µs fixture the homogeneous control's peak vertical reaction was 1.563 N, compared with 6.624 N for the heterogeneous case. Both cut into two pieces. This isolates the effect of the tested stiffness field in that fixture. Later experiments use a separate, denser outer-band model. [Material inputs](assets/2026-12-15_tomatomodel_cutlab/heterogeneous_tissues.json) · [Homogeneous control](assets/2026-12-15_tomatomodel_cutlab/homogeneous_control_cut.json) · [Heterogeneous cut](assets/2026-12-15_tomatomodel_cutlab/heterogeneous_cut.json)

## Why rotation remains a separate check

The cut halves can separate while still failing to topple naturally. The experiments measured two related effects. Particle–grid transfers can lose rotational motion, and the stresses and board contact after a cut can oppose further rotation. Halving the time step in an isolated free-rotation fixture left the angular error essentially unchanged. In a separate 6 mm grid fixture, the actual-cut state moved from 56° to 65.3° over 0.8 s, while the stress-free control reached nearly 90°. The difference supports checking the post-cut stress and contact state alongside the transfer method. [Free-rotation controls](assets/2026-12-15_tomatomodel_cutlab/free_rotation.json) · [Actual-cut trajectory](assets/2026-12-15_tomatomodel_cutlab/actual_cut_6mm.csv) · [Stress-free trajectory](assets/2026-12-15_tomatomodel_cutlab/stress_free_6mm.csv)

The consistent-mass prototype keeps off-diagonal mass terms that link grid nodes. In the isolated tomato-half test it reduced maximum angular-momentum budget error from 19.13% to roundoff scale. A later GPU prototype passed a prescribed cut screen. In a trajectory comparison, however, its pieces opened at a peak 1.17 m/s versus 0.248 m/s for the original lumped-mass run at the same particle count. The comparison includes differences in the formulations and clocks. Refinement and viscosity reduced opening speed in subsequent prototype tests, while the viscosity test raised the measured peak blade force. The M6.4 calibration series therefore continued on the original lumped-mass PIC/FLIP–MUSL GPU path. The prototype, the post-cut torque cases and the proposed transfer alternatives remain comparison evidence. [Angular-momentum budget](assets/2026-12-15_tomatomodel_cutlab/consistent_mass.json) · [GPU prototype](assets/2026-12-15_tomatomodel_cutlab/consistent_mass_gpu.json) · [Trajectory comparison](assets/2026-12-15_tomatomodel_cutlab/matched_cut_comparison.json) · [Viscosity trial](assets/2026-12-15_tomatomodel_cutlab/consistent_mass_viscosity.json)

## What the earlier calibration controls taught us

- **Time step changes force as well as cost.** In the 30,520-point lumped-mass sweep, raising the step from 25 to 50 µs reduced observed runtime from 36.43 to 22.36 s for about 0.605 simulated seconds. The recorded unaveraged peak also fell from 7.77 to 5.78 N. Force-feedback timing requires its own refinement check. The M6.4 A, C and D comparisons use 25 µs and a 6 mm grid. B uses 12.5 µs for both cases. [Time-step sweep](assets/2026-12-15_tomatomodel_cutlab/timestep_comparison.json)
- **Compression checks tell us how the tissue and plate model behave.** At 4% nominal compression and 25 µs, the flesh and gel coupon forces differed from their analytical values by 9.7% and 12.8%, respectively. The standalone whole-tomato plate run reached 2.4 mm compression and a 5 ms mean peak force of 8.96 N, with cutting codes preserved. Independent measured force–displacement curves are still needed for calibration. [Coupon checks](assets/2026-12-15_tomatomodel_cutlab/compression_staircase.csv) · [Whole-tomato compression](assets/2026-12-15_tomatomodel_cutlab/whole_tomato_compression.json)
- **Support and friction affect the comparison.** A trimmed base increased the modeled support footprint and removed 2.31% of mass, so its cut changes geometry and mass together. In a separate comparison on the same flattened model, changing knife friction moved the averaged peak from 4.47 to 3.95 N. Those cases help separate geometry and tool effects from tissue stiffness. [Trimmed-base trial](assets/2026-12-15_tomatomodel_cutlab/flat_base.json) · [Knife-friction trial](assets/2026-12-15_tomatomodel_cutlab/knife_friction.json)
- **A cutting-work parameter can be inactive.** In the earlier 400 J/m² surface-threshold probe, 127 surface points accumulated work and zero reached the threshold. All points still received final side labels. The solver can record a point on one side of the blade even when its work threshold has not been reached. This distinction motivates the next screen. [High-threshold control](assets/2026-12-15_tomatomodel_cutlab/high_cutting_energy_control.json) · [BladeMaster v2, §III-C](https://arxiv.org/html/2609.27342v2#S3.SS3)

## M6.4-A–D · What we changed and measured

The 6 mm-grid experiments use the original reference blade with a 0.2 m/s downstroke. The reported early peak uses the 0–20 mm depth window and the interior statistic is the median over 20–40 mm, after averaging axial force over 0.5 mm depth bins. These are analysis windows, with skin rupture and tissue transitions still to be identified independently. The offline review checked step counts, finite histories, positive recorded deformation determinants, two final side codes and the recorded zero compatible shared nodes. The ten case records include the Stage A control reused in C. [Saved-state checks](assets/2026-12-15_tomatomodel_cutlab/saved_state_checks.json)

### A · Finer sampling near the surface

Subdividing 4,479 coarse surface points into eight children each changed the local spacing from 1.5 to 0.75 mm and the total count from 30,520 to 61,873. It preserved the parent mass and volume. Six isolated mixed-radius cases matched their expected impulses, including zero response for intact near neighbors and non-overlap. Some fine point centers lie outside the analytic surface because this subdivides existing parent volumes. The early peaks were 6.840 and 6.860 N. Runtime rose from 44.3 to 185.4 s. The added cost bought little change in this peak at the tested grid spacing. [Geometry](assets/2026-12-15_tomatomodel_cutlab/stage_a_geometry.json) · [Contact controls](assets/2026-12-15_tomatomodel_cutlab/stage_a_contact.json) · [Cut comparison](assets/2026-12-15_tomatomodel_cutlab/stage_a_cuts.json)

### B · Explicit thin skin versus an effective surface band

The same 64,532-point geometry was used for both B cases. One resolved a 0.21 mm skin layer separately from the flesh. The other assigned a thickness-weighted stiffness across the surface band. The mean force curves differed by 0.071 N RMS over the compared interval, and the averaged peaks were 9.517 and 9.505 N. Both took about 133 s. The 6 mm grid and single path limit what this comparison can say about local puncture or a thinner skin on a finer grid. [Geometry](assets/2026-12-15_tomatomodel_cutlab/stage_b_geometry.json) · [Settings](assets/2026-12-15_tomatomodel_cutlab/stage_b_settings.json) · [Cut comparison](assets/2026-12-15_tomatomodel_cutlab/stage_b_cuts.json)

### C · Stiffness of the effective surface band

Using the 30,520-point control again, the driver changed the effective modulus of the 1.5 mm surface band. It combined peel and flesh stiffness by their thickness fractions. The driver records the candidate peel measurements against Hetzroni et al.'s peel study. These effective band values are inputs to this representation and still need independent material validation. [Peel study](https://www.sciencedirect.com/science/article/abs/pii/S0925521410001821) · [Stage C settings and results](assets/2026-12-15_tomatomodel_cutlab/stage_c_skin_stiffness.json)

| Effective band modulus | Early peak | Depth of early peak | Interior median |
| ---: | ---: | ---: | ---: |
| 1.669 MPa | 6.840 N | 16.75 mm | 4.526 N |
| 3.554 MPa | 8.071 N | 16.25 mm | 5.261 N |
| 5.091 MPa | 9.961 N | 6.25 mm | 5.767 N |

The 5.091 MPa case produced the strongest and earliest peak of the three, so it served as a fixed comparison input for D. Force also rose in the interior window. Rupture timing and the force response at other speeds and contact conditions need independent checks. [Saved force curves](assets/2026-12-15_tomatomodel_cutlab/stage_c_force.csv)

### D · Gel compressibility

With the 5.091 MPa surface candidate and 86 kPa gel Young's modulus, the experiment changed only the gel's Poisson ratio. At fixed Young's modulus this changes both resistance to volume change and shear stiffness. Bulk modulus rose from 71.7 to 286.7 kPa across the sweep. The offline check verified common geometry, mass and Young's moduli, identical non-gel elastic fields and the specified gel values. Here $J$ is current local volume divided by reference volume. A mean near one can hide points that compress and points that expand, so the local RMS error measures the spread. [Gel settings and results](assets/2026-12-15_tomatomodel_cutlab/stage_d_gel_compressibility.json) · [Field checks](assets/2026-12-15_tomatomodel_cutlab/saved_state_checks.json)

| Gel Poisson ratio | Early peak | Interior median | Maximum sampled RMS volume-ratio error | Lowest sampled local gel $J$ | Final relative sideways displacement |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 0.30 | 9.961 N | 5.767 N | 2.98% | 0.846 | 0.73 mm |
| 0.40 | 10.078 N | 5.904 N | 2.76% | 0.857 | 1.14 mm |
| 0.45 | 10.120 N | 6.277 N | 2.60% | 0.863 | 2.00 mm |

All three recorded 24,181 substeps in about 35 s per run. The 0.30 control reproduced the Stage C force curve to roundoff on this fixture. The early peak occurred at 6.25 mm in each case. Local volume deviations decreased as interior force, work and sideways movement increased. This is evidence of a trade-off in the tested model. The chat proposed 0.40 as a working candidate and retained 0.45 for follow-up. A final choice still needs matched compression and cutting evidence, transfer sensitivity checks and review. [Per-run observations](assets/2026-12-15_tomatomodel_cutlab/README.md#material-screening-a-to-d) · [Li and Wang's distinct liquid-locule model](https://www.sciencedirect.com/science/article/pii/S0925521416301454)

![Saved gel comparison showing axial force, accumulated blade work and local volume change across the three Poisson ratios](assets/2026-12-15_tomatomodel_cutlab/stage_d_gel_compressibility.png)

## How the physical knife data is used

The Quantified Knife Project extract has 21,444 tomato rows, 107 recorded knife/trial IDs, and 21 knives. Raw peak force has a median of 16.07 N and spans 8.29–39.42 N across those IDs. The project's methodology describes five trials, and two knives have six IDs in this extract. The exploratory summaries retain all IDs pending a check of which trials qualify. These data compare real slicing forces across knives. Recorded stroke position and scale force are different measurements from CutLab's blade depth and axial reaction, and the export has no verified rupture marks or support-contact exclusions. Curve shapes and magnitudes are useful for screening, while calibration needs matched conditions and held-out tests. [Reference study data](https://github.com/seattleultrasonics/Quantified-Knife-Project) · [Methodology](https://seattleultrasonics.com/blogs/company/how-to-use-the-qkp) · [Extract summary and checked raw peaks](assets/2026-12-15_tomatomodel_cutlab/qkp_summary.json)

## What remains before Isaac Sim and RL

1. **M6.4-E through G.** Audit cumulative directional work per point and compare it with that point's threshold before selecting an intermediate surface-energy screen. Then compare planes through gel and septa and validate combined settings with matched compression, puncture, slower or slicing cuts, and held-out samples.
2. **M6.4-H and earlier open checks.** Test time step, grid alignment, particle sampling, arrested rotation, degenerate stencils, compact repeatability, contact capacity, and partial and multiple cuts on the tissue model. The earlier Figure 11 elastic reference still needs matched probes and refinement. [Earlier benchmark](2026-12-03_cutlab_3d_benchmark_comparison.md)
3. **M7.** Verify two-way simulated hand/tool reactions, collision and clock consistency, resets, observations and whole-loop memory and throughput. The saved timings measure individual CutLab fixtures. Paper 1 asks whether the full simulation can support efficient RL on the intended laptop hardware. [Scope and remaining gates](../planning/cutlab_roadmap.md)

The existing **208-test CPU component suite passed** during this review. The recorded GPU evidence comes from saved runs and the offline state checks. [Test receipt](assets/2026-12-15_tomatomodel_cutlab/component_tests.json)
