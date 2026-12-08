# CutLab evidence for the 9 December checkpoint

These records support the [progress report](../../2026-12-09_tomatomodel_cutlab_progress.md). The [manifest](manifest.json) identifies the source run directories, original SHA-256 checksums and published checksums. The few JSON files containing absolute local path prefixes now use relative paths. The simulations and their raw checkpoints, animations and diagnostic arrays are recorded in the local CutLab results folders. Current file hashes identify the inspected source. The M4 checkpoint has its own recorded source hashes.

## Reference and CUDA checks

| Evidence | What it records |
| --- | --- |
| [208-test receipt](component_tests.json) | CPU component suite rerun on 9 December, including the Warp CPU stencil check. |
| [Isolated CUDA validation](separate_cuda_validation.json) and [force sensitivity](force_sensitivity.json) | Saved Warp 1.16 qualification, one matched timing pair, and matched particle and grid comparisons. |
| [Regular A replay](regular_a_replay.json) | Common initial state and matched failure diagnostics from the 729-point CPU/CUDA comparison. |
| [Saved-state contact trial](contact_saved_state.json) and [full trajectory trial](contact_trajectory.json) | Changes to contact tested on a frozen state and through a path. |

## Incision and contact

- [Banana-parameter control](banana_parameter_control.json), [full incision](block_incision.json) and [independent motion](block_independent_motion.json) record distinct work, topology and displacement checks.
- [Material recontact](material_recontact.json), [material friction](material_friction.json), [blade friction](blade_friction.json) and [combined contact](combined_contact.json) record the prescribed-tool contact series. [M4 source checkpoint](m4_source_checkpoint.json)
- [Board slide](board_friction_slide.json) records the stationary-board friction control.

## Repeated cuts and compact storage

- [Initial parallel cuts](parallel_cut_initial.json), [gravity case](parallel_cut_gravity.json), [repositioned blade](parallel_cut_repositioned.json), [parallel cuts with board friction](parallel_cut_board_friction.json) and [intersecting cuts](intersecting_cuts.json) retain both failures and scoped passes.
- [Compact comparison](compact_comparison.json) and [independent repeat comparison](dense_compact_repeat.json) record trajectory differences as well as matching piece topology.
- [Four ordered cuts](four_cuts.json) and [five-piece independence and recontact](four_cut_validation.json) record the final block fixture. [Recontact plot](fourth_cut_recontact.png)

## Tomato geometry

- M6.1 smooth ellipsoid. [Geometry](ellipsoid_geometry.json) · [Cut](ellipsoid_cut.json)
- M6.2 dimpled ellipsoid. [Geometry](dimpled_geometry.json) · [Cut](dimpled_cut.json) · [Plot](dimpled_cut.png)
- [Saved-state checks](saved_state_checks.json) contain the 9 December offline cross-checks of the local four-cut and tomato arrays, with original file hashes. The history column for minimum $J$ comes from the run recorder. The final-state value is recomputed from the saved deformation tensors.
