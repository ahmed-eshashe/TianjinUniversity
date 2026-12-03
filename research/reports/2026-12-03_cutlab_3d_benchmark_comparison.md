# CutLab’s saved 3D bar runs against the published benchmark

3 December 2026

**The 27,000-point run with β = 0.99 closely follows the published linear TLMPM curve over the full quarter-second.** The gap is about **7.5 mm RMS** on the 1 m cube. Our pure PIC run shows the expected damping and a larger **44.8 mm RMS** gap against the published pure PIC curve. M1, the uncut elastic solver milestone, remains open until the measurement location, force and energy accounting, and numerical refinement are verified. The first cutting milestone is a controlled test of material separation. [Published Figure 11(b)](https://researchmgt.monash.edu/ws/portalfiles/portal/350907422/292716078_oa.pdf#page=20) · [CutLab roadmap](../planning/cutlab_roadmap.md)

## What the experiment measures

Imagine a thick elastic cube suspended by its top. At the start, gravity pulls the cube downward. The bottom stretches away from the top, then rebounds as the material pulls back. The **roller support** keeps the top from moving vertically and lets it slide horizontally. Figure 11 plots the up-and-down motion of one bottom corner. Watching the first stretch and rebound tells us about how hard the material pulls back, how fast the response travels through it, and how much motion the numerical method loses during each cycle. [TLMPM paper, §3.1 and Figures 10–11](https://researchmgt.monash.edu/ws/portalfiles/portal/350907422/292716078_oa.pdf#page=18)

The published linear TLMPM configuration and our 30³ driver use a **1 m cube**, **30 grid cells per axis**, and **one material point at each cell centre** for 27,000 material points. The points carry mass and deformation. The grid supplies the locations where the solver adds up forces and updates motion. The benchmark uses a compressible Neo-Hookean elastic law, Young’s modulus of 1 MPa, Poisson’s ratio of 0.3, and initial density of 1,050 kg/m³. Gravity is applied abruptly at 1,000 m/s² downward to create large deformation during the 0.25 s run. [Published setup, §§2.2.5 and 3.1](https://researchmgt.monash.edu/ws/portalfiles/portal/350907422/292716078_oa.pdf#page=18) · [Benchmark source record](assets/2026-12-03_cutlab_3d_benchmark/README.md#benchmark-setup-and-source-record)

Each step moves information between points and grid nodes. **PIC** gives a point the local average grid velocity, which smooths motion and can damp oscillation. **FLIP** adds the change in grid velocity to the point’s existing velocity, which tends to preserve more motion. β sets the blend for the particle velocity update. β = 0 is pure PIC and β = 0.99 gives 99% weight to the FLIP update. Both cases advance positions using the interpolated grid velocity. The paper’s **finite-element method (FEM)** provides an independent numerical reference for the same deformation. The closest implementation comparison is the paper’s **linear TLMPM trace at the same β**. [Paper, §2.2.3 Equations 13–16 and §3.1](https://researchmgt.monash.edu/ws/portalfiles/portal/350907422/292716078_oa.pdf#page=7) · [Local update sequence](assets/2026-12-03_cutlab_3d_benchmark/README.md#benchmark-setup-and-source-record)

## What the saved curves show

![Two displacement comparisons and their differences over time. The 30³ β = 0.99 trace almost overlays the published linear trace. The coarse case deviates more as it rebounds. Under pure PIC the saved trace rebounds lower than the published linear trace.](assets/2026-12-03_cutlab_3d_benchmark/vibrating_bar_comparison.png)

The upper plots show vertical displacement in metres. A negative value means the measurement point is below its own starting position. The lower plots subtract the published linear TLMPM trace from the saved trace at each physical time. A positive difference means CutLab placed the point higher than the paper’s curve at that instant. [Vector figure PDF](assets/2026-12-03_cutlab_3d_benchmark/vibrating_bar_comparison.pdf) · [Vector figure SVG](assets/2026-12-03_cutlab_3d_benchmark/vibrating_bar_comparison.svg)

| Curve | First stretch | First rebound | At 250 ms |
| --- | ---: | ---: | ---: |
| Saved 30³, β = 0.99 | −1.747 m at 88.6 ms | +0.023 m at 185.3 ms | −1.357 m |
| Paper linear TLMPM, β = 0.99 | ≈−1.751 m at 87.7 ms | ≈+0.032 m at 185.5 ms | ≈−1.364 m |
| Saved 8³, β = 0.99 | −1.697 m at 92.6 ms | −0.027 m at 183.6 ms | −1.336 m |
| Saved 30³, β = 0 | −1.512 m at 90.7 ms | −0.253 m at 184.1 ms | −1.059 m |
| Paper linear TLMPM, β = 0 | ≈−1.572 m at 90.7 ms | ≈−0.174 m at 182.8 ms | ≈−1.148 m |
| Paper FEM | ≈−1.715 m at 88.4 ms | ≈+0.041 m at 185.2 ms | ≈−1.390 m at 249.9 ms |

| Saved case | RMS gap to paper linear at the same β | Largest sampled absolute gap |
| --- | ---: | ---: |
| 30³, β = 0.99 | ≈7.5 mm | ≈20 mm |
| 8³, β = 0.99 | ≈42 mm | ≈112 mm |
| 30³, β = 0 | ≈45 mm | ≈89 mm |

- **The 30³ β = 0.99 run is the strongest match.** The bottom reaches its first low point within about 4 mm of the published linear trace’s low point, then rebounds to just above its starting height. The whole trace is also close to the independent FEM curve, with a gap of about 20 mm RMS up to the last plotted FEM sample.
- **The pure PIC run reproduces the direction of the damping effect.** It stretches less and rebounds lower than the 30³ β = 0.99 case, as the paper’s pure PIC trace does. Relative to that pure PIC trace, our first stretch is about 60 mm shallower and our rebound is about 79 mm lower. The curve identifies where to investigate. Measuring the energy and controlling the time steps will help establish the cause.
- **The 512-point run captures the overall stretch and rebound.** Its larger gaps can reflect resolution, time steps, and measurement location. The coarse grid uses a different near-corner point and takes 432 steps, compared with 1,630 steps in the 30³ β = 0.99 case. That gives each case a different number of velocity transfers over the same physical time. [Extracted reference and run metrics](assets/2026-12-03_cutlab_3d_benchmark/comparison_metrics.json)

## What the files can verify

- All three saved records end at 0.25 s. Step IDs are contiguous, the logged time increments match the step sizes, and every recorded scalar is finite. The minimum stored volume ratios $J=\det F$ are **0.880** for 30³ β = 0.99, **0.905** for 30³ pure PIC, and **0.911** for 8³. $F$ is the matrix describing local stretch and shear. Its determinant $J$ gives the signed ratio of current volume to original volume implied by that matrix. The CSV gives the range of that stored quantity at each step. Checking the shape formed by the actual point positions requires those positions. [Closed-run receipt and input hashes](assets/2026-12-03_cutlab_3d_benchmark/closed_runs.json)
- **The probe is the main comparison limit.** The driver measures displacement at the first material point $X=(h/2,h/2,h/2)$, which is 16.7 mm inward along each axis at 30³ and 62.5 mm at 8³. The paper describes a bottom corner and illustrates it with a marked particle. The exact probe reconstruction for each scheme remains to be confirmed. Matching coordinates and measurement conventions could change the gap. The CSV contains a single near-corner displacement, so a separate corner trace requires more saved state. [Probe and source record](assets/2026-12-03_cutlab_3d_benchmark/README.md#benchmark-setup-and-source-record) · [Published probe, Figures 10–11](https://researchmgt.monash.edu/ws/portalfiles/portal/350907422/292716078_oa.pdf#page=20)
- **Time step and constraint details still matter.** The driver recalculates an adaptive time step and multiplies the calculated bound by a local safety factor of 0.2. For the 30³ β = 0.99 run the steps were about 135–186 µs, excluding the last clipped step. The paper specifies the deformation-dependent step bound. The exact step history for Figure 11 remains to be confirmed. CutLab also projects out vertical motion at the top after the grid update and after the second transfer to the grid in MUSL. Compare that second projection with the support handling used in the reference. With fixed β, a smaller step means more transfers in the same second, so a change in damping can accompany a decrease in step size. [Paper, §2.2.4 Equations 17–19 and §2.3](https://researchmgt.monash.edu/ws/portalfiles/portal/350907422/292716078_oa.pdf#page=8) · [Benchmark support and remapping](assets/2026-12-03_cutlab_3d_benchmark/README.md#benchmark-setup-and-source-record)

I extracted the three relevant vector paths from the accepted manuscript’s Figure 11(b), identified each by its legend colour, and scaled their plot coordinates using the printed time and displacement ticks. I linearly interpolated the saved and extracted curves at 2,501 evenly spaced times in their shared interval. RMS is the square root of the mean squared point-by-point difference. The table’s extrema come from the stored samples and the figure’s path vertices. The published values are graphical estimates. The receipt records the PDF and CSV hashes, plot anchors, exact calculated gaps, and the source snapshot available at comparison time. [Digitized figure data](assets/2026-12-03_cutlab_3d_benchmark/figure11b_digitized.csv) · [Comparison receipt](assets/2026-12-03_cutlab_3d_benchmark/comparison_metrics.json)

## What to verify before cutting

The local prescribed-label prototype now passes small fixtures within the 129-test component suite. These include an uncut control, impulse transfer through a partial connection, independent motion and impulse isolation for a full separation, and a 64-point fixture with two prescribed intersecting cuts. The next cutting check is a loaded block comparison with the M1 results as its reference. [Component test receipt](assets/2026-12-03_cutlab_3d_benchmark/component_tests.json)

1. **Measure the same movement.** Confirm how the reference evaluates the bottom corner, ideally from its original data or benchmark implementation. In the next instrumented run, save both a validated corner estimate and the nearest material point. Check the corner estimator against a known translation and a known linear stretch first. Compare full traces, first-stretch depth and time, and first rebound. Agree on tolerances for the new check using reference precision and numerical sensitivity.
2. **Measure how much the result depends on the numerical step and grid.** At fixed grid spacing, use smaller time steps and compare on the same physical time axis. Then compare grid sizes at a common observation location and with the time-step effect controlled. Keep a record of actual time steps and transfer counts. Test and explain the pure PIC discrepancy as a damping diagnostic. This distinguishes error due to time stepping from damping introduced when velocities are repeatedly averaged.
3. **Check the inside of the cube as well as its corner.** Save point positions, velocities, deformation matrices, and support reactions at agreed times. Reconstruct local deformation from neighboring positions and compare it with the stored $F$. Look for local inversion or separation. Account for vertical momentum using gravity and the roller’s impulse. Track kinetic, elastic, and gravitational energy, including the expected transfer losses and the residual from time integration. This catches a failure mode seen in an older local prototype, where the geometry inverted while the stored strain looked healthy. [Prior geometry counterexample](../simulation/tomato_cutting_right_arm/experiments_external/tomato_persistent_mpm_gate3_20261110_v02/reports/saved_geometry_audit.json)
4. **Start with prescribed separation after those M1 checks.** Keep the simple elastic block. Under a small matched load, the uncut block should carry force across the whole body. A partial cut should carry it through the intact bridge. A complete cut should let separated faces move independently after withdrawal, with the labels persisting. Total mass should stay constant and net momentum should follow the applied impulses. Check for zero unintended grid coupling across open, fully separated faces, including during the MUSL remap. Those controls give a reference for the next moving-blade test. [CutLab roadmap, M2–M3](../planning/cutlab_roadmap.md) · [BladeMaster v2, §§III-C–D](https://arxiv.org/html/2609.27342v2#S3)

```mermaid
flowchart LR
    A["Saved uncut bar<br/>Figure 11 compared"] --> B["Verify the same point<br/>Refine time and grid"]
    B --> C["Check deformation,<br/>momentum and energy"]
    C --> D["Test uncut, partial and<br/>fully separated blocks"]
    D --> E["Test a moving blade"]
```

**The next run worth preparing is the instrumented 30³ bar with both probe definitions and physical diagnostics.** The two probe traces would quantify the location effect directly. The same recording would then support the smaller-step and grid comparisons.
