# Evidence for the 5 December CutLab checkpoint

Read the results and their scope in the [progress report](../../2026-12-05_tomatomodel_cutlab_progress.md). The [audit manifest](evidence.json) records SHA-256 fingerprints of the original run files. Each copied table preserves the original bytes. The two extracted contact tables record their source paths within the CutLab workspace. The full failure states and traces are preserved in that workspace.

## Component checks and prescribed separation

- [Component receipt](component_tests.json) gives the 195-test result, command, baseline commit and hashes of the actual source and tests in the local checkout.
- [M2 summaries](m2_validation.csv) and [common-time histories](m2_histories.csv) cover the 26 deterministic, 60 ms prescribed-label cases. Peak transfer is peak momentum in the right half normalized by the magnitude of the originally applied impulse.
- [Rigid blade contact](blade_contact.csv) records the prescribed-tool normal-contact demo. [Progressive-label demo](progressive_cut.csv) records label assignment and its separate scripted separation phase.

## Moving-blade pairs

The 44 completed traces form 22 full-step/capped pairs at 216 material points. The case summaries give parameters, work, impulses, reaction magnitudes and numerical guards. In these summaries, `completed` counts individual points that reached the work threshold.

| Group | Pairs | Saved records |
| --- | ---: | --- |
| Work sharpness and step-size combinations | 9 | [Cases](m312b/summary_core.csv) · [Pairs](m312b/pairs_core.csv) |
| Material work scale, blade speed and travel | 6 | [Cases](m312b/summary_physical.csv) · [Pairs](m312b/pairs_physical.csv) |
| Pure FLIP controls | 3 | [Cases](m312b/summary_damping.csv) · [Pairs](m312b/pairs_damping.csv) |
| No contact, no threshold crossing, rotation and short edge | 4 | [Cases](m312b/summary_controls.csv) · [Pairs](m312b/pairs_controls.csv) |

## Instability at finer resolution

- [Failure summary](m3_failure_summary.csv) records the last saved invalid state for each probe. Fields requiring a complete trace are blank when only the failure snapshot was present. Centre penetration removes the contact sphere radius from the maximum sphere overlap and takes the positive part.
- [Contact spikes](m3_contact_spikes.csv) extracts the two selected-particle events from the local replay windows. Applied impulse divided by particle mass is the isolated velocity change before grid redistribution.
- [Damping control](m312b/onset_damping_control.csv) records the two runs with β = 0.9. Neither reaches a particle work threshold.
