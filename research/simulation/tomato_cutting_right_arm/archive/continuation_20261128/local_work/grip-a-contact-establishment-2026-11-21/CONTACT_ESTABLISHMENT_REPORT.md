# Grip A contact-establishment checks — 21 November 2026

All experiments are isolated here. Baseline controller, scene assets, physics, 1920 Hz physics stepping, 20 Hz control, actuator parameters and the 50 N contact guard remain unchanged. No demonstrations or training were started.

| Test | Result | Simulated seconds | Max windowed load, including stop (N) |
|---|---|---:|---:|
| touch_yield_01 | Fail | 0.0667 | 99.40 |
| preload_ramp_02 | Fail | 0.0635 | 106.07 |
| known_baseline_restore_03 | Pass | 3.0000 | 3.79 |
| palm_support_04 | Fail | 0.0698 | 80.55 |
| near_touch_05 | Fail | 0.0609 | 92.36 |
| anchored_prefix_06 | Pass | 9.0000 | 3.81 |
| recruit_ring_07 | Fail | 10.0000 | 4.06 |
| recruit_ring_08 | Fail | 12.0000 | 5.34 |

## Findings

The original saved baseline terminal state holds for three seconds when restored with its recorded command targets. This control test argues against reset history alone explaining all of A’s failures. It does not eliminate all initialization effects.

For the A variants, the recorded sequence is initial motion under gravity, limited contact, then rapid loading before a stable opposing multi-finger grasp is established. A small preload ramp, palm-below orientation, and near-touch initialization did not resolve it. The tests do not demonstrate that A is impossible. They demonstrate that these initialization/contact-establishment methods fail under the unchanged guards.

Geometric derivatives confirm that increasing the tested curl coordinates moves the intended fingertip surfaces toward the handle. Reconstructing geometry from the measured initial poses reproduces the intended small clearances, ruling out an obvious initial pose mismatch. Authored-hull geometry is still not a certificate for all details of the native collision representation.

## Contact-preserving route

The offline search preserved the measured baseline thumb/index witness points. It could follow a short prefix; by nominal target fraction 0.30 it remained 7.88 mm away from the requested interpolated hand translation, so the route was stopped. The accepted nominal prefix through 0.25 is not a completed quarter of a validated task: the solution itself lags the interpolation target.

The partial native test restores the baseline, settles for one second, interpolates six screened joint-target waypoints over five seconds with the original per-command bounds, and requests a three-second hold. Recorded baseline preload offsets are retained. The knife is never attached or pose-commanded after reset. Its world handle drift and rotation are checked because the offline path assumes it remains stationary. The native guards determine whether that assumption actually holds.

Partial native test result: passed; see anchored_prefix_06/hold_result.json and any stop_state.json for the exact outcome.

The partial motion changed palm gap from 38.40 to 38.19 mm: only 0.21 mm improvement. The knife largely followed the hand; passing its hold checks is not substantial progress toward palm seating.

The support-finger sweep found that ring and pinky need to open from their folded baseline posture to approach the handle. The ring test retains all original thumb/index/middle targets, changes only the ring target at 20 Hz, and asks for three seconds of uninterrupted ring load above 0.3 N while opposition remains. It does not release the index or claim full A.

Ring trial 07 used a 1.10 rad lower command bound and missed the continuous-support criterion. Trial 08 uses a 1.06 rad lower command bound (within unchanged joint limits), retains all other support targets, and evaluates its last three seconds after a longer settling interval. This is an experimental command/preload adjustment, not a physics or force-limit change. No index unloading was performed.

No full pickup-to-wrap route or cutting-ready grip has been established. No cutting disturbances were applied. A remains the approved visual target; it must not be used as a successful training label.

## Evidence

Every native observer function matches the original AST, and simulation/actuator construction lines match the original source. Configuration rate/solver/damping/effort fields were checked against the frozen base. All 217 frozen baseline hashes match. Each trial retains its executed source, config, result, logs and images. Failed tests were not replaced or erased.


## Final interpretation and next boundary

The partial transition passed retention guards but improved palm clearance by only 0.21 mm. It is a safe small adjustment, not a successful palm-seating regrasp.

Ring trial 07 exceeded 0.3 N in 4,229 of 5,760 final-window physics samples (73.4%); trial 08 did so in only 6 of 5,760 samples (0.10%). These are sample fractions, not contiguous hold durations. Both failed the predeclared sustained-support requirement. Trial 08 ended at 0.146 N ring load, with 5.21 mm maximum relative handle drift and 4.28 degrees maximum relative rotation; its peak windowed contact load was 5.34 N. The stronger command moved/reoriented the knife and did not reliably add support. The existing thumb/index/middle grasp remained loaded, and the index was never unloaded.

No further blind force/angle escalation is warranted from these results. The next implementation must model contact migration and object motion during finger recruitment, verify that an added contact resists the intended load direction, and only then transfer support. A receding-horizon/contact-mode planner should start from the measured stable state and validate each support transition, rather than replay a relative-pose interpolation or initialize an unloaded final grasp. This is a proposed engineering direction, not an implemented or validated controller.

No full natural wrap, cutting-load qualification, demonstration collection, or training has been completed. All eight native trial outputs remain separate and preserved. Historical preservation checks confirmed 2,068 earlier files and all 3,125 pilot frames unchanged; see recording_preservation.json.
