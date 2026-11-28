# Ring-supported handover experiment, 22 November 2026

Scope: isolated simulation engineering diagnostic. Preserve all archived controllers, prior results, scene configuration, physics and safety limits. No training, demonstration collection, load transfer or lift.

## Changes and interpretation

Trial 01 used the previous orientation prerequisite and a loaded-command offset at entry. It lost ring support during an orientation correction handover, so entry was blocked.

Trial 02 preserves the loaded arm command offset at every orientation correction leg. It passed orientation correction and maintained four-finger support during entry, but hit the unchanged knife tracking guard. The entry wrist followed measured knife pose. Subsequent source inspection also found that the entry offset/checked arm goal was applied only at control updates and overwritten by nominal interpolation between updates. Consequently the trial cannot isolate the causal effect of wrist following. Do not reuse that entry hook as the recommended implementation.

Trial 03 holds the checked arm command between control updates, keeps its loaded offset throughout, and anchors the wrist to the planned world path. A measured-knife contact fit updates the ring nominal angle. Ring feedforward changes are capped at 0.0001 rad per 20 Hz update (0.002 rad/s); existing force feedback and its bounds remain. Motion pauses below 0.50 N ring force, without four-finger support, or with more than 0.001 rad contact-target backlog. Initial settling requires one second of supported 0.50–0.65 N ring load. The native contact model decides whether support actually persists.

The geometric refit fits the virtual finger configuration. Only its ring target is used as new feedforward; thumb/index/middle continue the original compliant feedback and pinky/yaw follow the checked path with entry biases. Virtual force feasibility is therefore supplementary evidence, not proof of native commanded preload support. Recorded native forces and guards remain decisive.

## Unchanged guards and acceptance

Original actor functions, scene/runtime physics, pre-lift sequence and launch settings except output directory are checked by validate.py. Additional existing diagnostic thresholds stay fixed: four finger window loads above 0.30 N with thumb/index opposition; stop after more than 0.20 s support loss; board support above 0.05 N; knife tracking under 2 mm/0.02 rad with the existing loss timer; knife velocity at most 0.2 m/s and 1 rad/s; part window caps palm 4 N/thumb 8 N/other fingers 4 N; no unexpected lift. Original collision, joint, force-window and velocity stops remain active.

Pilot route is the first five dense samples (approximately 1 mm planned inward movement), bounded to 45 simulation seconds. Native success requires completing that route plus a three-second supported hold. Qualification additionally requires measured palm-gap reduction of at least 0.5 mm. Completion would qualify this small pilot only, not full palm seating, lifting, cutting, repeatability or training readiness.

All new runs and source snapshots are saved within this folder; earlier outputs remain untouched. Trial exit code alone is not diagnostic success: the unchanged parent pickup actor can exit nonzero because no lift is attempted. Read palm_result.json and VALIDATION files.
