# Ring support through handover and inward motion

22 November 2026. Isolated simulation work; no training, demonstrations or lift.

The revised handover and ring-target controller completed the short commanded path and a three-second hold with four-finger support in every recorded control window. The broader inward-seating pilot does **not** qualify: measured palm-gap reduction was only **0.245 mm**, below the predeclared **0.5 mm** requirement. Palm contact remained zero; final palm gap was **36.161 mm**. This is not the requested firm, palm-seated cutting grip yet.

## What changed

Only new isolated tools in this folder were changed. The orientation continuation preserves the loaded arm-command offset at each correction handover. The new entry hook holds its checked arm command between control updates, keeps the wrist on the planned world trajectory, and refits the ring contact target against the measured knife pose. Ring feedforward remains rate-limited to 0.002 rad/s and the existing force-feedback bounds and safety guards remain intact.

The earlier entry experiment applied the arm offset only on control-update frames, then reverted to nominal interpolation between frames. Trial 03 fixes this. Because wrist following and this command-holding defect both changed between trials 02 and 03, the comparison does not isolate a single cause of drift. See METHOD.md for the complete scope and qualification criteria.

## Native trials

| Trial | Result |
| --- | --- |
| native_handover_01 | Orientation prerequisite lost ring support during a correction handover. Entry blocked. |
| native_handover_02 | Orientation passed with loaded-command continuity. Entry preserved support but stopped at the unchanged knife-tracking guard after 3.30 s. The entry implementation also had the between-update command defect described above. |
| native_handover_03 | Orientation passed. Full short commanded entry path plus 3.00 s hold completed; support retained in all 476 windows over 23.80 s. Actual inward seating still insufficient. |

## Trial 03 measurements

| Measurement | Result |
| --- | --- |
| Planned palm-gap reduction | 0.982 mm |
| Measured palm-gap reduction | 0.245 mm (about 25% of planned) |
| Start / final measured palm gap | 36.406 / 36.161 mm |
| Palm load | 0 N throughout entry |
| Ring load, min / max | 0.335 / 0.783 N |
| Ring load at end | 0.524 N |
| Support threshold | 0.300 N; no unsupported entry windows |
| Minimum thumb / index / middle load | 2.361 / 1.195 / 1.105 N |
| Maximum thumb / index / middle load | 2.828 / 1.590 / 1.563 N |
| Minimum board load during entry | 0.972 N |
| Maximum knife position tracking error | 0.308 mm (2 mm threshold) |
| Maximum knife rotation tracking error | 0.017129 rad, about 0.981 degrees (0.02 rad threshold) |
| Initial arm command discontinuity | 2.66e-15 rad, numerical precision |
| Online geometry/static force target checks | 476 / 476 passed |
| Final supported endpoint hold | 3.00 s |
| Native path-and-hold result | Passed |
| Inward-seating qualification | Failed: actual inward reduction below 0.5 mm |

The ring-force minimum occurred near stopping at the endpoint. It recovered without crossing the support threshold, but the 0.035 N minimum margin is small. One successful support-preservation run does not establish repeatability. Static virtual contact fits do not replace native contact measurements.

## Preservation and limits

All **1,321** prior manifest entries matched, with zero mismatches. Original actor function ASTs and the pre-lift sequence matched. Runtime knife materials and solver audit matched the prior baseline runtime records; launch arguments changed only the output directory. Scene configuration was asserted unchanged by the hook. No physics, safety thresholds or baseline files were changed. No training, demonstrations, lift or load transfer was started. Native processes have exited.

The unchanged parent pickup actor exited 1 because its full lifted-pickup success condition was not attempted. The diagnostic result is in palm_result.json; the stricter overall qualification is in VALIDATION_native_handover_03.json.

## Remaining work

Retain this isolated handover/contact-target implementation as the current support-preservation candidate. Investigate why roughly three-quarters of planned palm-gap reduction is lost to actual hand/knife response, including knife rotation, before extending the route. Use measured inward displacement as an acceptance criterion, keep the support and tracking limits fixed, and check the stopping transition's narrow ring-force margin. Repeatability, full palm contact, lifting and cutting remain unvalidated. Training stays blocked.

## Evidence and reproduction

- METHOD.md: implementation changes, guard thresholds and interpretation.
- run_contact.py, handover_contact_hook.py, contact_target.py, orientation_continuous_hook.py: current isolated candidate tools.
- native_handover_03/executed_*: source snapshots used for the run.
- native_handover_03/palm_result.json, palm_progress.jsonl, live_goal_checks.jsonl: native results and target checks.
- VALIDATION_native_handover_03.json: preservation and measured seating qualification.
- seating_measurements.json: time-sampled palm-gap measurements.
- comparison.json, ring_support_comparison.png: trial 02/03 comparison.
- native_handover_03/palm_checkpoint_4_review.png: actual endpoint image, showing a board-supported grip, not a palm-seated cutting grip.
- replay_geometry_checks.json (7/7) and contact_target_replay.json (5/5): preflight replay checks.

To reproduce, use the isaaclab_6 Python environment with PYTHONDONTWRITEBYTECODE=1 and OPENBLAS_NUM_THREADS=1, run run_contact.py with a new unused output directory name, then validate.py with that name. Do not overwrite prior runs. The live checks are computationally expensive: trial 03 took approximately 94 minutes of wall time.
