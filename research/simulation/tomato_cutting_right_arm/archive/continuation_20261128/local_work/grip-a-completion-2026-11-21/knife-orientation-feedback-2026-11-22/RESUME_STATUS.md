# Knife orientation feedback — 22 November 2026

A bounded knife-orientation correction passed one native Isaac Sim trial when applied directly after the supported pickup hold. It reduced measured orientation error from 0.061859 rad (3.544 degrees) to 0.019407 rad (1.112 degrees), inside the unchanged 0.02 rad (1.146 degrees) acceptance bound. Final knife position error is 0.674 mm, inside the unchanged 2 mm bound. The knife pose and four-finger support were held for three seconds. This is an orientation-correction result, not a palm-seating or cutting qualification.

## Method
The isolated tool measures the actual knife and palm transforms, preserves their relative pose for the next small correction, and plans at most one degree toward the desired knife orientation. The knife remains geometrically grounded on the existing board. Each correction is checked at nine poses for original joint/IK/geometry limits, strict four-finger static support and positive board-reaction feasibility. Contact projection is explicitly separate from the real compliant contacts; it does not teleport or reset the simulated object. Ring preload-clearance sweeps at start/middle/end check the unchanged command floor.

During execution the original actor tick, thumb/index/middle pressure control and existing ring feedback remain active. Motion pauses below the ring control band. Each leg is bounded to eight simulation seconds; at most four legs are allowed. The successful trial needed two. All prior velocity, force, support-loss and unexpected-lift guards remain in force. No retention reference was reset, and no load transfer or lift was commanded.

## Three preserved native trials
1. orientation_01: attempted the previous connection before orientation correction. The connection reached the existing ring-target floor and timed out at virtual path 5.45/6.5 seconds without an endpoint hold. No orientation cycle executed.
2. orientation_02: unchanged repeat. Same type of prerequisite failure at virtual path 5.50/6.5 seconds. No orientation cycle executed. These results show the previous connection is not reliable across acquired grips.
3. orientation_prebridge_01: reordered the same bounded correction to immediately follow the original acquisition and isolated three-second four-finger hold, before the problematic connection. Two one-degree planned corrections passed live preflight and executed. Orientation qualified after 10.3 simulation seconds of correction/settling (offline planning pauses excluded).

## Support evidence in successful correction
Board support stayed at least 1.545 N. Thumb, index and middle minima across correction were 2.321, 1.193 and 1.144 N. Ring support dipped to 0.291 N for one 0.05-second control window, below the 0.3 N support threshold but within the unchanged 0.2-second stop allowance. Therefore do not describe support as continuously above threshold. During the final qualifying three-second hold, minimum thumb/index/middle/ring forces were 2.341 / 1.229 / 1.363 / 1.025 N.

## What remains unqualified
The final knife pose passes, but the full hand state does not match the old repaired-path start: hand position error 2.622 mm (bound 2 mm), hand rotation error 0.023817 rad (bound 0.02 rad), and maximum hand-joint error 0.011821 rad (bound 0.01 rad). These tolerances were not relaxed. Actual palm gap is 36.268 mm and palm seating was not attempted.

Next, adapt and recheck the initial portion of the palm path from this measured, orientation-corrected grip rather than assume that returning the wrist to the old hypothetical start preserves knife orientation. The successful correction should also receive repeatability validation before promotion. Its final angular margin is only about 0.034 degrees below the bound; one passing trial is not a robustness claim. Training remains unstarted and blocked.

## Preservation
All three runs verified 892 prior manifest entries without mismatch. Original actor functions and original pre-lift sequence prefix remain unchanged. Runtime knife materials and solver audits match the prior native run. Launch arguments differ only in output directory. Engineering hooks are new isolated files; baseline controller, physics, assets and safety limits are unchanged. No demonstration collection or training occurred. Original full-pickup success remains false (no lift attempted), so the actor exits 1; orientation_result.json records the independent correction result.

## Evidence
- offline_correction_plan.json / offline_prebridge_correction_plan.json: nine-pose preflights for both sequence options.
- blocked_connection_comparison.json: two prerequisite failures and ring floors.
- orientation_prebridge_01/orientation_result.json: passing native correction and telemetry.
- orientation_prebridge_01/orientation_plans.json: two live plans and full checks.
- VALIDATION_orientation_prebridge_01.json: preservation, metrics and full old-start mismatch.
- orientation_validation.png: measured knife error and finger loads; not a synthetic grip image.
