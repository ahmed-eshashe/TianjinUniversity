# Evidence for the 15 December CutLab checkpoint

The [progress report](../../2026-12-15_tomatomodel_cutlab_progress.md) connects these records to the development milestones. The [experiment index](../../cutlab_experiments.md) pairs the records below and the earlier controls with their figures. The [manifest](manifest.json) gives the original CutLab paths, source checksums and published checksums. Published JSON paths use the CutLab root as their base. Large numeric checkpoints and the runnable experiment drivers are stored in the local run folders identified by the receipts.

## Anatomy and rotational controls

- [Anatomy volumes](anatomy_geometry.json), [tissue inputs](heterogeneous_tissues.json), [heterogeneous cut](heterogeneous_cut.json) and [homogeneous control](homogeneous_control_cut.json) record the first test of region-dependent stiffness.
- [Free rotation](free_rotation.json), [consistent-mass CPU comparison](consistent_mass.json), [GPU prototype](consistent_mass_gpu.json), [matched trajectory comparison](matched_cut_comparison.json) and [viscosity trial](consistent_mass_viscosity.json) record conservation, motion and force as distinct outcomes.
- [4 mm actual-cut trajectory](actual_cut_4mm.csv), [6 mm actual-cut trajectory](actual_cut_6mm.csv) and [6 mm stress-free trajectory](stress_free_6mm.csv) record post-cut tilt, torque, kinetic energy and volume diagnostics.

## Compression, speed and contact controls

- [Time-step comparison](timestep_comparison.json) extracts the original 30,520-point step sweep with source paths and hashes.
- [Coupon compression](compression_staircase.csv) and [whole-tomato compression](whole_tomato_compression.json) are simulated plate tests. [Trimmed base](flat_base.json) and [knife friction](knife_friction.json) show how support and friction can affect the recorded force.
- [High cutting-work threshold](high_cutting_energy_control.json) records limited threshold activation despite completed side assignment.

## Material screening A to D

| Stage | Recorded evidence | Figures |
| --- | --- | --- |
| A · Surface sampling | [Geometry](stage_a_geometry.json), [mixed-radius contact](stage_a_contact.json), [cut comparison](stage_a_cuts.json) | [Force and work](../cutlab-experiment-figures/stage_a_surface_sampling.png) · [Sample geometry](../cutlab-experiment-figures/stage_a_geometry.png) |
| B · Thin versus effective skin | [Geometry](stage_b_geometry.json), [run settings](stage_b_settings.json), [cut comparison](stage_b_cuts.json) | [Force and work](../cutlab-experiment-figures/stage_b_thin_skin.png) · [Skin geometry](../cutlab-experiment-figures/stage_b_geometry.png) |
| C · Effective surface stiffness | [Settings and comparisons](stage_c_skin_stiffness.json), [force traces](stage_c_force.csv) | [Force and work](../cutlab-experiment-figures/stage_c_skin_stiffness.png) |
| D · Gel compressibility | [Settings and comparisons](stage_d_gel_compressibility.json), [force traces](stage_d_force.csv), run receipts for [0.30](stage_d_nu030_summary.json), [0.40](stage_d_nu040_summary.json) and [0.45](stage_d_nu045_summary.json) | [Force, work and volume](stage_d_gel_compressibility.png) · [Final states](../cutlab-experiment-figures/stage_d_final_states.png) |

The [offline checks](saved_state_checks.json) bind all tested cut summaries and state arrays, including the fields saved for the D sweep. The [208-test receipt](component_tests.json) records the separate CPU component suite and source hashes.

## Physical reference extract

[Seattle Ultrasonics' Quantified Knife Project](https://github.com/seattleultrasonics/Quantified-Knife-Project) supplied the public knife data. The [tomato summary](qkp_summary.json) reports aggregates across recorded trial IDs, converted to newtons. The per-trial export remains in CutLab. See the [dataset license](qkp_LICENSE.txt).
