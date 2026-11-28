# Drift control while opening ring and little fingers

23 November 2026. Both isolated native tests have finished. Baseline controller, physics, original safety limits, and earlier experiment outputs were preserved. No training, demonstration collection, or intentional lift/load transfer was performed.

Neither test qualified for the larger finger opening. The measured-contact-only variant retained four-finger support for its full 45-second bounded test, but knife displacement reached the added 1 mm advance gate and opening paused. The handle did not reach the palm. The previously completed small-opening diagnostic remains unchanged; these tests do not replace it.

## Changes tested

Both variants start from the actual supported pickup and orientation prerequisite, rebuild the nominal 68-degree ring / 80-degree little path from the measured grip, and validate nine route samples plus ring-preload sweeps. Every 0.2 seconds, a measured-knife geometric fit checks contact feasibility and proposes a ring target. Ring feedforward changes at at most 0.002 rad/s, alongside the existing 20 Hz ring-force adjustment. Wrist targets are interpolated over 0.2 seconds with the loaded arm offset preserved.

Trial 01 also translates the wrist opposite measured planar knife drift, with gain 0.5, a 1 mm magnitude cap, and a 0.1 mm/s correction-rate cap. Trial 02 uses gain zero, retaining the nominal wrist path and measured-knife ring contact refit. It is a comparison of these complete variants, not proof of an isolated physical cause; their acquired grips differ slightly and neither has repeatability evidence.

Both variants add a conservative 1 mm knife-displacement advance gate. Existing 2 mm / 0.02 rad tracking stops, 0.2-second tracking/support-loss timers, force caps, velocity limits, preload envelope, and board-support stop remain unchanged. The prior 0.30 N board advance gate is retained. The fixed initial knife pose remains the tracking reference; it never follows drift. Virtual grounding used for geometric fits does not teleport the native knife.

## Results

| Measurement | Wrist correction + contact refit | Contact refit only |
| --- | --- | --- |
| Output | native_feedback_01 | native_contact_only_02 |
| End condition | Existing position-tracking stop | 45-second bound, incomplete path |
| Opening-phase time | 8.30 s | 45.00 s |
| Path advancement | 2.59% | 20.67% |
| Supported force windows | 166 / 166 | 900 / 900 |
| Maximum knife displacement | 2.056 mm | 1.174 mm |
| Maximum knife rotation error | 0.01615 rad | 0.00952 rad |
| Minimum ring force | 0.335 N | 0.327 N |
| Minimum board reaction | 0.922 N | 0.990 N |
| Actual ring opening | 1.351 degrees | 0.485 degrees |
| Actual little-finger opening | 0.244 degrees | 2.034 degrees |
| Final palm gap | 36.861 mm | 36.435 mm |
| Palm gap increase | 0.512 mm | 0.142 mm |
| Palm / little-finger measured load | Zero | Zero |
| Validated online targets | 42 / 42 | 225 / 225 |
| Full-target supported hold | Not reached | Not reached |

The second test stopped advancing at approximately 6.6 simulated seconds. Displacement later settled near 1.174 mm while support persisted. This is a supported partial posture, not a completed opening or palm grip. Its final stationary interval must not be counted as the required endpoint hold. Qualification requires the complete path, a three-second supported endpoint hold, and measured ring/little opening of at least 1/5 degrees. Neither variant passed.

The first test failed position tracking, not rotation tracking. Opposite-drift wrist correction did not arrest the knife and is not qualified for continued use. The contact-only variant avoided that stop in this trial, but its smaller motion and pause mean it does not establish drift control throughout the intended opening.

## Validation and preservation

Offline feedback screens passed: eight sparse replay fits, forty sequential rate-limited gain-0.5 fits, and forty sequential gain-zero fits. These are geometry/static-force screens, not physical execution demonstrations. Each native run passed the pickup/orientation prerequisites, nine live route checks, and nine preload checks. The native force and pose traces remain the execution evidence. In particular, refitted virtual thumb/index/middle contacts do not replace their original native force feedback.

Both final validations checked 1,925 earlier manifest entries with zero mismatches. Original actor function ASTs and pre-lift sequence matched. Runtime knife materials and solver-order audits matched prior records. Launch arguments differed only in the output directory; the scene configuration was asserted unchanged. Both simulation processes exited. Their parent exit code is 1 because full lifted-pickup success was not attempted; the diagnostic outcomes are in open_result.json.

## Next engineering question

The unresolved issue is maintaining knife position while changing the supported posture. A useful next isolated diagnostic is to identify small wrist/contact-target changes that produce measured restoring knife motion before combining them with more finger opening. Use bounded, support-gated perturbations and the existing limits, compare against a matched hold-only control, and validate targets before native execution. Do not assume that moving the wrist opposite knife displacement restores the knife: the tested variant did not. This proposed diagnostic has not been run. Do not relax the 1 mm pause simply to pass the target, promote either variant, or start training.

## Files

- comparison.json and support_and_drift.png: numerical and plotted comparison.
- VALIDATION_native_feedback_01.json and VALIDATION_native_contact_only_02.json: preservation, physics, support, and actual-opening checks.
- native_feedback_01/ and native_contact_only_02/: separate results, force/pose traces, images, and executed-source snapshots.
- feedback_hook.py / run_feedback.py: gain-0.5 variant.
- contact_only_hook.py / run_contact_only.py: gain-zero variant.
- feedback_target.py: bounded, validated measured-knife contact fit.
- CONTRACT.json and CONTACT_ONLY_CONTRACT.json: experiment settings and qualification.
- final_artifact_hashes.json: hash inventory of this experiment, excluding itself and bytecode caches.
