# Saved CutLab 3D benchmark evidence

The three CSVs are preserved copies of the complete 0.25 s NumPy vibrating-bar runs. The comparison uses the linear curves for β = 0 and β = 0.99 and the independent finite-element curve in Figure 11(b). The published values are estimates extracted from the plotted vector paths. [Benchmark report](../../2026-12-03_cutlab_3d_benchmark_comparison.md) · [Primary figure](https://researchmgt.monash.edu/ws/portalfiles/portal/350907422/292716078_oa.pdf#page=20)

## Saved runs

| Case | Completed steps | Saved record |
| --- | ---: | --- |
| 27,000 points, β = 0.99 | 1,630 | [CSV](runs/vibrating_bar_n30_beta0.99_safety0.2_T0.25.csv) |
| 27,000 points, β = 0 | 1,652 | [CSV](runs/vibrating_bar_n30_beta0.0_safety0.2_T0.25.csv) |
| 512 points, β = 0.99 | 432 | [CSV](runs/vibrating_bar_n8_beta0.99_safety0.2_T0.25.csv) |

The original and preserved CSV bytes matched before publication. The closure record gives the SHA-256 fingerprints and the completed step counts. Its driver hash was captured at review time. The saved CSVs give time, the local step size, one signed vertical displacement, the lowest and highest stored volume ratios, and maximum particle speed per step. [Closure record](closed_runs.json)

The extracted reference CSV uses seconds and metres. The comparison interpolates the two curves on 2,501 equally spaced times across their shared domain. The metric receipt records the source PDF fingerprint, original plot coordinates, extrema, largest gaps and RMS differences. [Digitized reference](figure11b_digitized.csv) · [Metric receipt](comparison_metrics.json)

## Benchmark setup and source record

The standalone benchmark driver `benchmarks/vibrating_bar.py` calls the time update in `cutlab/musl.py`. The driver samples cell centres in a 1 m unit cube at 1,050 kg/m³, uses Neo-Hookean elasticity with Young's modulus 1 MPa and Poisson's ratio 0.3, and applies gravity of 1,000 m/s² downward. It starts at rest, locks only vertical velocities of top grid nodes and reports the closest sample to the reference origin at `(h/2, h/2, h/2)`. The step size adapts to the current deformation using a local safety factor of 0.2.

The update evaluates stress, adds gravity and advances grid momentum. Interpolated grid velocity advances point positions. The PIC/FLIP blend advances stored point velocity. MUSL transfers that velocity back to the grid for the deformation update. The top vertical constraint is applied after the momentum update and after the MUSL remap. [Published method, §§2.2–2.3](https://researchmgt.monash.edu/ws/portalfiles/portal/350907422/292716078_oa.pdf#page=5) · [Driver fingerprint](comparison_metrics.json)

## Component test scope

The local 129-test pass includes preset labels, compatible grid fields, a single-field control, small partial and full separation fixtures, and a 100-step intersecting-cut test with 64 points. In the latter test only the region given an impulse moves and the assigned labels persist. The receipt records the local source hashes and test command. The next evidence comes from matched-probe M1 refinement and a loaded 3D block comparison for M2. [Component test receipt](component_tests.json) · [Roadmap](../../../planning/cutlab_roadmap.md)
