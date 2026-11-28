# More open little finger and less curled ring finger

22 November 2026. Isolated geometry screening and two native Isaac Sim tests. Baseline, physics, safety limits and previous results preserved. No training, demonstration collection or intentional lift/load transfer.

A **small coordinated opening retained support**, but the larger adjustment failed. The change is modest and does not establish the desired palm-wrapped cutting grip.

## Results

| Measurement | Larger trial: native_open_01 | Smaller trial: native_open_02 |
| --- | --- | --- |
| Nominal ring / little target | 68 / 80 degrees | 69 / 85 degrees |
| Native path and 3 s hold | Failed before endpoint | Passed |
| Measured ring opening | 1.390 degrees at stop | 0.505 degrees |
| Measured little-finger opening | 8.969 degrees at stop | 4.862 degrees |
| Final ring / little angle | 68.598 / 80.932 degrees | 69.377 / 85.040 degrees |
| Minimum ring force | 0.077 N | 0.411 N |
| Maximum ring force | 0.913 N | 1.095 N |
| Minimum board support | 0 N | 0.234 N |
| All opening windows supported | No | Yes, all 257 windows |
| Maximum knife position error | 1.381 mm | 0.840 mm |
| Maximum knife rotation error | 0.013222 rad | 0.006312 rad |
| Opening elapsed simulation time | 19.30 s | 12.85 s |
| Supported final hold | Not reached | 3.00 s |
| Final palm gap | 37.051 mm | 36.597 mm |
| Change in palm gap | Increased 0.703 mm | Increased 0.191 mm |
| Palm / little contact force | Zero | Zero |

The larger trial stopped at approximately 94% of the path on the existing **board-support guard**; ring support also dropped. The log shows declining board reaction before the stop. This demonstrates failure to retain the required support, but does not isolate a single causal mechanism.

The smaller trial's opening qualification was declared separately before its launch: at least 0.5 degrees actual ring opening, 3 degrees actual little opening, and a supported 3 s hold. It met that narrow criterion, with only about 0.005 degrees margin on ring opening. Do not describe this as a robust or substantial ring-posture correction. It does **not** qualify the larger trial's 1 / 5 degree criterion. Both outcomes remain in their original output folders.

## Geometry findings

At a fixed wrist pose, reducing the ring angle from about 70 degrees to 68 degrees intersected the handle in the rigid geometry screen; opening the little finger much below approximately 80 degrees also encountered the handle. A simpler command to straighten both fingers would therefore be inappropriate from this starting configuration.

The planner jointly adjusted wrist pose and the virtual contact configuration while fixing the desired ring/little angles. Initial fits preserved fingertip contacts but violated the existing 2 mm blade-clearance requirement. Adding that clearance constraint to the fit produced static-feasible 68/80 and 65/75 degree candidates. The 65/75 candidate was **not** tested natively.

Both native trials rebuilt nine transition poses from their actual corrected starting grip. All nine poses passed geometry, IK/corridor, fingertip contact, static force and board-wrench checks. All nine ring-preload sweeps also passed. Native results still differed from static predictions, which is why geometry feasibility is not treated as proof of support.

## Isolated controller changes

A new hook runs after the unchanged supported pickup and orientation prerequisite. It follows the checked coordinated wrist/finger path, preserving the loaded arm-command offset. Initial arm-target discontinuity was zero in both tests. Ring feedforward is limited to 0.002 rad/s; little-finger motion to 0.02 rad/s. Existing ring feedback and its [-0.028, 0] rad bias envelope remain intact. Thumb/index/middle retain the original compliant feedback. The trajectory pauses when support is insufficient for advancement, and requires a final supported hold.

Existing guard thresholds remain: four supporting finger window loads above 0.30 N with thumb/index opposition, support-loss timer 0.20 s; board reaction above 0.05 N; knife tracking 2 mm / 0.02 rad with its existing timer; per-part force caps palm 4 N, thumb 8 N, other fingers 4 N; knife speeds 0.2 m/s and 1 rad/s; no unexpected lift. Original actor joint/collision/contact/force guards remain unchanged. The bounded trial duration is 45 simulation seconds.

## Preservation and validation

Both validation reports checked **1,567** prior manifest entries, with zero mismatches. Original actor function ASTs and pre-lift sequence matched. Runtime knife materials and solver audit matched prior runtime records. Launch settings differed only in the output directory. Scene configuration was asserted unchanged by each hook. All output is separate from the baseline and prior runs.

The parent actor exits 1 because its full lifted-pickup success condition is not attempted. Read open_result.json and the validation JSON for these diagnostic outcomes. Both native processes finished. The earlier replay window was closed to free GPU memory; its saved launcher and output remain available.

## Next work and learning gate

Retain the smaller posture as an isolated candidate, not a promoted baseline. The little finger remains strongly curled, the ring changed very little, neither palm nor little finger carries measured contact, and the palm gap grew slightly. This has not shown an improvement in palm seating or a human-like firm cutting grip.

A larger opening needs a different coordinated wrist/handle path that keeps the knife supported on the board while preserving ring contact. Evaluate measured opening, board reaction and palm-gap change together. Repeatability and deeper opening remain unvalidated. Do not start training or demonstration collection on this result.

## Files

- native_open_01/open_result.json and native_open_02/open_result.json: native outcomes and forces.
- VALIDATION_native_open_01.json and VALIDATION_native_open_02.json: preservation, measured angles and qualification.
- native_open_02/open_start_review.png and open_hold_review.png: actual before/after views.
- support_checks.png: force and path traces for both tests.
- fixed_wrist_screen.json, coordinated_candidates.json, clearance_candidates.json: offline screens.
- sampled_open_path.json, sampled_small_path.json: offline transition checks.
- native_open_*/open_live_plan.json and open_preload_checks.json: actual live preflight evidence.
- run_open.py / open_hook.py / plan_open.py: larger trial tools.
- run_small.py / open_small_hook.py / plan_open_small.py: smaller trial tools.
- SMALL_TRIAL_CONTRACT.json: predeclared smaller qualification.

Metadata note: early offline fit outputs (coordinated_candidates.json, clearance_candidates.json and sampled_open_path.json) stored rotation optimizer coordinates under wrist_rotation_change_rad without their 0.01 scale factor. Treat those metadata vectors as 0.01-radian units. The candidate rotation matrices, all geometry checks and pass/fail results are unaffected. The field was corrected before native runs; native measurements are authoritative.
