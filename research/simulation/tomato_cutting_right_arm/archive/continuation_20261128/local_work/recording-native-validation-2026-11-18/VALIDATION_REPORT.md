# Native recording validation — 18 November 2026

## Decision
Partial validation only; do not start the six-episode pilot or training. Camera update and archive-integrity checks passed on one existing short-knife development case. Both recording-off and recording-on pickups passed unchanged task criteria. Exact recording equivalence was NOT established. Medium and wide pairs were not run after this unresolved first-pair result. No controller/physics/asset repair was made.

## Missing kitchen USD layer
Indoor.usd references a missing UnitsAdjust-238947e75d6c04db8e8a7b24e401cb90.metricsAssembler sublayer. No matching file was found in the supplied kitchen tree. The root explicitly authors metres and Z-up. Its customLayerData maps metrics-assembler write layers to seventeen kitchen appliance/container/cabinet prims; this is evidence of its purpose, not proof that the missing content is harmless. Plain USD loaded 3,583 prims while skipping the layer. Native runs completed using the existing assets. Their diagnostic stream mutes USD warnings, so absence of that particular native log warning does not prove resolution. Do not delete the reference, fabricate a replacement, or certify a fully restored scene. Obtain the matching asset layer/package or assess the affected transforms separately if exact asset restoration is required. See usd_sublayer_audit.json.

## Runs and preservation
The matched configuration came from v52/datasets/open_index_short_development03/configuration.json, an existing successful DEVELOPMENT case, not a new pilot or final test placement.
- short_off: complete successful pickup.
- short_on: diagnostic infrastructure failure before any recorded frame: this installed SimulationContext lacks current_time. Preserved, not counted as a grasp failure.
- short_retry_on: diagnostic corrected to get_physics_step_count(); complete successful pickup.
The injected source changes only save_demo_observation; AST outside that function is identical. Recording-on uses the original record_demo flag and isolated bounded recorder. Additional held-state camera reads occur once per phase for diagnostics, so this comparison tests recording plus those diagnostics, not an isolated disk-writer effect. Full executed source and configurations are saved in each output.

## Measured outcome
| Measurement | Off | On |
|---|---:|---:|
| Saved task success | True | True |
| Maximum fixed-window contact load N | 46.36605 | 44.30087 |
| Actor wall seconds (not complete process startup) | 351.88 | 452.72 |

Recording/diagnostics added approximately 28.7% actor wall time in this pair. This is one pair, not a performance distribution. On-run recorded 616 frames at 20 Hz across eight movement/hold phases; archives use 553.8 MiB. Validation outputs totaled approximately 622.0 MiB at audit time. No six-case collection output exists.

## Camera and file checks
All 616 image reads advanced sensor frame counters and retained the same physics-step count and cached joint/knife poses during the read. All 616 RGB hashes differed over the moving episode. At eight phase-entry held-state repeats, depth was exactly identical; RGB mean absolute changes ranged approximately 0.16–0.34 on a 0–255 scale. These support updating images with stable held-state depth, not a measured zero-latency exposure guarantee. Cached state comparisons and the physics counter do not expose all internal solver state.
Every saved frame passed timestamp cadence, command continuity, finite joint-state, action bounds, delta-label and RGB-hash checks; successful complete metadata exists. Depth validity was around 88.2% over the full image. Invalid pixels remain explicitly masked, not filled from object truth. Image checks alone do not establish metric calibration or alignment of each rendered pixel to same-step object geometry.

## Equivalence finding
Both trajectories were sampled on common native steps, with 2496 shared samples. Maximum differences were approximately 0.017496 rad in joint positions and 0.021933 rad in commanded targets. The raw knife-pose maximum component difference is 0.002859; it mixes translation and quaternion components and must NOT be labeled a millimetre displacement. Phase timing and total sample counts differed. Pointwise contact-load differences include shifted contact transients and are not a calibrated peak-force comparison.
First target divergence was 2.98e-8 rad at 0.5625 s; first measured joint divergence was 1.19e-7 rad at 0.6125 s, after recording began at 0.5 s. Knife/contact divergence above the audit's 1e-9 component threshold appeared at 17.35 s. These results do not prove recording caused the differences, but they also do not establish equivalence. No acceptable trajectory tolerance was retroactively invented to turn this into a pass.

## Next diagnostic, not executed
Before scaling up, use a bounded same-configuration off/off repeat to measure baseline variability, then separate sensor-render-only from frame-writing effects if needed. Keep controller, physics, visual inference, initial conditions and native success criteria unchanged; predeclare comparison measures and tolerances. Inspect whether render/update calls change numerical state beyond the currently observable caches. Only after that question is resolved should the medium/wide development pairs proceed. Such diagnostic runs are separate from the six prospective pilot episodes and training.

## Integrity
All 217 frozen files still match; original kitchen root hash recorded; no existing source/physics/asset or pilot manifest changed. No training started. All native processes launched by this validation finished. Evidence: short_comparison.json, frame_and_difference_audit.json, final_integrity.json and per-run outputs.


## Follow-up off/off repeat
See BASELINE_VARIABILITY_REPORT.md and baseline_variability.json. The new OFF repeat exactly matches the ON saved trajectory, while the original OFF differs equally from both. The earlier discrepancy is therefore also present with recording disabled; it does not by itself establish a recording effect. Broader equivalence remains unqualified.


## Recording completion correction
The later medium/wide audit found complete=false in all three recording-on metadata files, including short_retry_on. Earlier prose claiming successful complete metadata was incorrect. Simulator task success and frame validity remain supported; archive finalization is a blocker. See MEDIUM_WIDE_VALIDATION_REPORT.md.
