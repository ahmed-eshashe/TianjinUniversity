# Learning handoff — preparation only

No training or demonstration collection is authorized or running. This directory contains diagnostic simulations and offline analyses. Preserve the existing six-episode pilot as a legacy pickup dataset; it does not demonstrate the newly requested palm-supported grip.

The revised initialized wrap has passed the four declared blade-load probes: ±1 N along knife-local Y and ±0.5 N along local Z, with unsupported recovery. This establishes a useful terminal-state target. It does not establish a reliable acquisition trajectory, complete tomato cutting, generalization to other knives, or hardware safety.

Before collecting new demonstrations:

1. Complete a guarded transfer from the existing pickup to the supported wrap. Reject any run that trips contact, joint, blade-contact, tracking, or final hold checks. Initialized endpoint successes must never be labeled successful pickups.
2. Integrate a passing transfer with an actual visual pickup from the board. Test the complete sequence and recovery without any knife pose writes after reset. Test reproducibility before changing rest poses or knife types.
3. Check head-camera observability and freshness along the new motion. The gravity-directed staging experiments put part of the knife outside the head-camera frame. Their ground-truth-assisted controller is a privileged engineering teacher, not an observation-only policy.
4. Resolve the action interface before recording: the old pilot stores 13 position targets at 20 Hz. Some new transfer tests also command finger velocities. Recording only their position targets would omit part of the teacher's action. Either validate an equivalent position-only teacher or extend the isolated action/recording schema to include velocity targets. Do not silently mix incompatible episodes.
5. Verify a new isolated recorder against that final action schema, including command timing, camera synchronization, archive finalization, force/phase labels, and failure flags. Preserve all existing recordings.

Proposed learning sequence after these prerequisites and explicit authorization:

- Learn supported hold and recovery near the validated terminal grip, using separately validated small reset perturbations. A successful hold is only a hold.
- Learn the contact-transfer segment with the accepted teacher or a separately authorized reinforcement-learning curriculum. Privileged contact and object state may supervise the teacher/critic; do not claim the actor observes them unless its observation contract explicitly includes them.
- Combine visual approach, pickup, transfer, and cutting-ready orientation; evaluate end to end on held-out initial conditions.
- Expand to short and wide knives only after the medium-knife sequence passes. Keep per-knife and per-rest-pose results separate.

Every future dataset episode should identify initialization type (board reset, restored pinch, initialized wrap), action schema version, physics/controller hashes, camera timestamps, grasp phase, safety stops, and independently checked task outcome. Failed experiments and diagnostic images are not positive demonstrations.

The baseline controller, physics, actuator limits, and original data remain unchanged. See VALIDATION_REPORT.md and CURRENT_VALIDATION.json for the current evidence and outstanding failures.

## 21 November resumed closure diagnostics

Tests 19–21 resumed after a successful GitHub HTTPS connectivity check. All three failed before a palm-supported stationary hold: angular-speed guard in 19 and 21, loss of opposing three-finger support in 20. The balanced-rate test 21 reduced the sampled palm gap to 15.92 mm but rotated the knife by about 34.6 degrees and lost little-finger contact. This is partial acquisition motion, not a successful grasp. See CLOSURE_TRIALS.md and the per-test native results.

The next engineering task is contact-aware motion that limits unwanted rotation while seating the handle; repeating uniform finger curling or increasing force is not supported by these results. Full board pickup, reproducibility, and final load validation remain outstanding. No new demonstrations or training should start from these failed traces.
