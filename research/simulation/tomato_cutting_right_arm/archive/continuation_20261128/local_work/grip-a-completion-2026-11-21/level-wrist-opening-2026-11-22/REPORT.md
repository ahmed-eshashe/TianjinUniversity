# Further finger opening with coordinated wrist motion

Started 22 November and finished 23 November 2026 (Asia/Shanghai). New isolated tools and results only. Baseline, physics, existing safety limits and all earlier results preserved. No training, demonstration collection or intended lift/load transfer.

**Neither new path qualified for the larger opening.** Keeping planned wrist height constant retained board support, but the knife drifted beyond the unchanged 2 mm position limit. Fixing wrist orientation as well did not remove that drift. The previously qualified small-opening diagnostic remains the last completed supported posture test; it has not been promoted to the baseline.

## Tested changes

The preceding failed 68/80-degree path raised its planned wrist by approximately 0.534 mm while board support declined. This motivated a level-height path; the earlier observation was a hypothesis, not proof of causation.

The new fit constrains world-space wrist height while fitting fingertip contacts and checking blade clearance, self-collision, reachability, static force and board reaction. Both new native tests target nominal ring/little angles of 68/80 degrees. Trial 01 allows a small wrist rotation. Trial 02 fixes wrist orientation and uses horizontal wrist translation instead.

A conservative controller advance gate requires board reaction at least 0.30 N. This is an additional pause condition; the original 0.05 N board-support **stop** threshold is unchanged. Existing ring advance threshold, force feedback, preload envelope and force/velocity/tracking stops remain unchanged. Both new trials retained strong board support, so this additional board gate did not explain their eventual stop.

## Native results

| Measurement | native_level_01 | native_fixed_02 |
| --- | --- | --- |
| Wrist path | Fixed height; orientation adjustable | Fixed height and orientation |
| Result | Knife-position tracking stop | Knife-position tracking stop |
| Path completed | 37.49% | 24.26% |
| Opening elapsed simulation time | 10.40 s | 9.55 s |
| Actual ring opening at stop | 0.937 degrees | 1.031 degrees |
| Actual little-finger opening at stop | 3.253 degrees | 2.071 degrees |
| Minimum ring force | 0.343 N | 0.290 N |
| Four-finger support | All 208 windows supported | One 50 ms unsupported window out of 191 |
| Minimum board reaction | 0.995 N | 0.995 N |
| Maximum knife position error | 2.060 mm | 2.059 mm |
| Maximum knife rotation error | 0.015108 rad | 0.015209 rad |
| Actual wrist-height change range | -0.0399 to +0.00014 mm | 0 to +0.1025 mm |
| Palm-gap change | Increased 0.335 mm | Increased 0.365 mm |
| Final palm gap | 36.628 mm | 36.658 mm |
| Final supported hold | Not reached | Not reached |
| Palm / little-finger load | Zero | Zero |

Both runs stopped because position error exceeded 2 mm for longer than the existing 0.2 s timer. Rotation remained below its 0.02 rad limit. Trial 02 had a brief ring-force dip to 0.290 N at elapsed 1.15 s; it recovered before the support-loss timer expired. It must not be described as uninterrupted four-finger support.

Qualification required completing the path and a three-second supported hold, with at least 1 degree measured ring opening and 5 degrees measured little opening. Neither run qualified. Their partial finger openings do not supersede the previous smaller successful diagnostic.

## Preflight and execution evidence

Each native run reacquired the supported grip from the actual initial simulation and passed the existing orientation prerequisite. Neither was restored from a hand-placed final pose. Each rebuilt nine path samples from its live corrected grip; all passed geometry/IK/static force checks. All nine ring-preload sweeps passed. Planned height range across each route was numerical zero (1.39e-17 m).

The original compliant thumb/index/middle feedback remains in use; the geometric fit is not itself a native force controller. The recorded force and pose traces are decisive. The final planned-versus-actual joint-angle audit is saved in finger_tracking_audit.json. These differences and the knife drift show that static contact feasibility is insufficient to predict native execution; the audit does not isolate a single cause.

Original actor function ASTs and pre-lift sequence matched. Runtime knife materials and solver audit matched prior records. Launch arguments changed only output directory. Both validations verified **1,747** prior hash-manifest entries with zero mismatches. Scene configuration was asserted unchanged. All prior results remain intact. Both native processes finished.

The parent actor's exit code is 1 because its full lifted-pickup criterion was not attempted. Read open_result.json for these diagnostics. No force cap, support stop, knife-tracking tolerance, speed limit, physics parameter or baseline controller was relaxed or changed. The isolated planner/controller changes are confined to this directory.

## Offline candidates

The 68/80-degree level-wrist goal and the 68/80-degree fixed-orientation goal passed static geometry/support checks. A 65/75-degree level-wrist goal failed static force feasibility and was not executed. All these screens are saved, including failures.

## Interpretation and next engineering question

Level-height coordination kept the knife supported on the board, unlike the preceding larger-opening attempt, but did not retain its position. Fixed wrist orientation alone also did not control knife drift. Palm seating did not improve; the gap grew, and palm contact remained absent.

The next engineering change should address measured knife drift during finger opening while retaining contact and board-support checks. Candidate directions include a validated wrist correction driven by measured knife displacement and a contact-force allocation consistent with the commanded finger posture. Those directions are not yet implemented or validated here. Do not increase opening targets, relax tracking limits, promote either path to the baseline, or start training on these results. Repeatability, substantial finger opening, palm contact, lift and cutting remain unvalidated.

## Evidence files

- CONTRACT.json: target and qualification criteria.
- level_candidates.json / fixed_rotation_candidates.json: offline target checks.
- sampled_level_path.json / sampled_fixed_rotation_path.json: offline transition checks.
- native_level_01 and native_fixed_02: immutable native output directories with source snapshots, plans, preload checks, contacts and poses.
- VALIDATION_native_level_01.json / VALIDATION_native_fixed_02.json: preservation and actual opening metrics.
- comparison.json / support_and_drift.png: native force, drift and path comparison.
- finger_tracking_audit.json: planned/actual finger configuration at each stop.
- run_level.py / level_hook.py / plan_level.py / search_level.py: first isolated implementation.
- run_fixed_rotation.py / fixed_rotation_hook.py / plan_fixed_rotation.py / search_fixed_rotation.py: second isolated implementation.
