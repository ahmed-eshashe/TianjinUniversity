# Isolated pickup placement — 22 November 2026

A revised starting placement passed the original pickup sequence in native Isaac Sim and reduced the measured palm-to-handle surface gap. It is an isolated engineering candidate, not a replacement baseline, a learned policy, a firm palm grip, or a completed pickup-to-palm connection.

## Measured result

| Matched stage | Original placement, run 48 | Revised placement, run 51 |
|---|---:|---:|
| Balanced before lift | 38.723 mm palm gap | 36.150 mm |
| Successful pickup, before ring recruitment | 38.860 mm | 35.727 mm |

The completed pickup therefore finishes **3.134 mm closer to the palm** in this single trial. Gaps were computed from the actual native hand/knife poses and joints using the saved cooked collision geometry, not from a rendered image or planned target. Palm contact remains zero; approximately 36 mm still separates the handle from the palm. This is a modest placement improvement, not natural-grip completion or repeatability qualification.

Run 51 retains the original thumb/index/middle contact controller and original approach, closure, balance, initial-lift, lift and hold sequence. The original balance check passed, the knife lifted clear of the board, and the original stationary hold passed. At pickup completion, grip-point displacement from the original initial-lift reference was 1.090 mm and rotation 3.032 degrees, within the unchanged 10 mm / 15 degree limits. Maximum logged guarded load over the entire trial was 30.846 N; continuation-only peak was 2.923 N. No force threshold was relaxed.

## What changed

The isolated calibration applies a fixed transform to the current visual hand target, before approach. It combines a 7.5-degree rotation about the development knife's long axis and a nominal 2 mm sideways offset. Rotation about the chosen development pivot also translates the wrist; the 2 mm term is NOT the total wrist displacement. The exact homogeneous transform is in `placement_route_audit_51.json` and each run's `isolated_placement.json`.

The open-hand preshape was adjusted to fit the revised placement. Grasp closure logic, gains, effort limits, friction, solver, collision geometry, timestep, force checks, velocity limits and retention checks were not changed. Runtime targeting applies a fixed development calibration to the current image prediction; it does not use runtime knife truth to choose that target. Offline geometry screening and the already-existing contact-aware ring continuation use diagnostic state. No claim of a newly learned or generalised policy is made.

Both accepted native placement candidates passed 89 discrete cooked-geometry samples covering joint-space approach, descent and ordered index/thumb/middle closure, plus the original full motion-corridor preflight. These sampled checks are not a continuous collision proof; original native guards remained active.

## Attempts retained separately

- **49, native:** 7.5-degree rotation plus nominal 4 mm offset. Reduced the on-board palm gap to 34.818 mm, but thumb force did not meet the unchanged pre-lift balance gate. Stopped before lift. This was not counted as a successful pickup.
- **50, geometry only:** same wrist target with a +0.05 rad thumb starting-yaw adjustment. Rejected because the sampled thumb closure intersects the board. No native run was launched. The copied candidate's summary geometry fields originated in 49; the explicit sweep samples and failed overall gate are authoritative for this changed thumb pose.
- **51, native:** 7.5-degree rotation plus nominal 2 mm offset, without that extra thumb-yaw adjustment. Original pickup passes; subsequent ring support qualification fails as described below.

Straight movement toward the palm and several larger/rotated offsets were rejected during offline screening because of board clearance, handle overlap or unreachable contact geometry. Original screen baselines can themselves fail the stricter zero-overlap geometric screen; they were not reclassified as failed native baseline pickups.

## Ring support and remaining blocker

The unchanged isolated ring-recruitment continuation was recomputed from run 51's actual lifted state. The original thumb/index/middle support passed all 313 recorded control samples (the first is a partial averaging interval). The ring made contact, but its longest qualifying support streak was only **2.1 seconds**, below the required three seconds. At 15.642 seconds into continuation, ring support was below the 0.3 N threshold for more than 0.2 seconds. The continuation stopped and is **failed**, even though the original pickup remains successful.

Final averaged loads: thumb 2.375 N, index 1.359 N, middle 1.373 N, ring 0.226 N; palm and pinky zero. The ring position target had reached the existing experiment's post-contact lower target bound, 1.205876 rad. The measured native contact-direction audit supports opening as the inward preload direction at this contact, but no further preload correction was executed or qualified. See `ring_contact_direction_audit.json`.

The earlier initialized palm-supported target is still outside run 51's unchanged exact retention envelope: 42.429 mm grip-point displacement and 34.321 degrees rotation versus 10 mm / 15 degrees. Do not append that target, reset the reference, or count the separately initialized palm hold as a connected pickup.

## Next engineering step

Keep run 48 as the preserved previously successful pickup-to-ring prefix. Treat run 51 as the closer-placement pickup candidate only. Before advancing toward the palm, stabilise ring contact at the revised live geometry under the same support, force, velocity and retention gates. Then repeat the closer pickup and support hold, and search for a palm approach compatible with the initial grip and unchanged retention envelope. Do not execute the rejected thumb sweep or the old out-of-envelope palm target.

## Preservation and provenance

`VALIDATION_51.json` confirms 217 baseline/source/asset files, 294 prior connection artifacts and 102 earlier palm-contact artifacts unchanged. `source_patch_verification.json` reconstructs the executed actor from the original and verifies that its only changes are the two documented isolated hook insertions. All original actor functions and the original selected sequence are identical. Hook/helper snapshots match. Recorded knife materials and solver settings match run 48.

Only new position-target/preshape calibration and separate diagnostic outputs were added. Existing evaluation results and recordings were not edited. No demonstration collection, training, cache deletion, environment-setting change or physics change occurred. About 84 GB remained free at the end of simulation.

**Outcome files:** `pickup_placement_51/result.json` and `pickup_result.json` report original pickup success; `bridge_result.json` reports the failed ring continuation. Do not use `result.json` alone as a full-connection pass. `final_review.png` shows the held knife after the continuation stop, not a palm-supported grip.
