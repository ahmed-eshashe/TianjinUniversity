# Palm contact review — 22 November 2026

Palm contact was not achieved. Offline screening found a hard geometric obstruction for the current lifted grip and rejected one alternative pre-lift target. No native simulation, demonstration collection, or training was started in this investigation.

## Current stable grip

The preserved ring-support run `closer_ring_repeat_54` remains the latest successful supported pickup: thumb, index, middle and ring support held for the final 12 seconds. Palm contact was absent, with approximately 36.61 mm surface separation. This investigation does not replace or requalify that result.

The existing retention reference permits at most 10 mm displacement of the fixed grip point and 0.261799 radians (approximately 15 degrees) relative knife rotation. A separating-plane certificate proves that every handle pose within that envelope remains at least **8.179783 mm** from the cooked palm geometry. This deliberately ignores finger, arm and force restrictions, so adding stable-finger requirements cannot remove the obstruction. The summed authored palm and handle contact offsets are 4.000000 mm, leaving at least 4.179783 mm beyond those offsets. Rest offsets are zero.

The certificate uses the exact saved reference from run 54. Independent 60-digit arithmetic, an explicit extremizing legal pose, and 20,000 sampled legal poses verified its support-function bound. The 8.18 mm value is a lower bound, not a claimed attainable minimum Euclidean gap. A 1 micrometre numerical allowance still leaves a positive bound. Geometry, guards and offsets use the project's existing coordinate convention; the USD metadata declares metersPerUnit=0.01. No units setting was altered.

Evidence: `palm_reachability_certificate.json`, `certificate_verification.json`, and their reproducible audit scripts.

## Alternative initial acquisition screened and rejected

An offline hypothetical table-supported target brought the palm and thumb/index/middle/ring distal surfaces to approximately 50 micrometres from the handle. At a 60-degree knife roll relative to the saved resting pose, it passed hand-only clearance, arm IK/corridor and conservative static gravity-wrench checks. These were screening results, not proof of physical acquisition or stable dynamic contact.

Full robot collision checks then rejected this target. Clipping actual board/counter mesh triangles against cooked robot convexes found 103 intersection records involving wrist links 4–7 and the adapter. These are convex/mesh records, not 103 distinct robot bodies. Link 7 and the adapter are rigidly attached to the hand base, so changing only the arm IK solution cannot resolve those intersections for this same hand pose.

A separate, partial hypothetical board-supported path stopped at fraction 0.10: its hand-board clearance was 0.998305 mm against the unchanged 1 mm requirement. This small local optimization shortfall is not evidence that every new acquisition path is impossible. The target's full-body intersections independently rule out executing this particular path. Neither the path nor its initial state was acquired in native simulation.

Evidence: `grounded_palm_target_screen.json`, `grounded_endpoint_environment.json`, `wrist_rigidity_check.json`, and `grounded_acquisition_route.json`.

## Next development step

Search for a different initial hand/wrist pose and acquisition location that establishes palm contact while the knife is genuinely supported by the board, before the first lift. First require complete robot/board/counter clearance, then a continuous approach and seating path with thumb/index/middle/ring support and the existing force, velocity, blade-clearance and joint limits. Validate that path in a fresh isolated native episode only after offline screening passes.

Preserve the current stable lifted grip and its original reference. Do not recenter or reset that reference to permit an unsupported regrasp. A new episode must form its completed grip and establish the original retention reference before its first intended load transfer/lift; it must not bypass guards or use artificial knife pose writes during acquisition. Unexpected loss of board support must abort the unqualified acquisition.

No safe executable palm-acquisition path was found in this investigation. Training and demonstration collection remain blocked pending physical validation of the intended palm-supported grip.

## Preservation and validation

All outputs are isolated in this directory. Hash verification found no changes across the 217-file baseline manifest and the four prior experiment manifests (235, 184, 294 and 102 files). Baseline controller, physics, safety thresholds, prior recordings and evaluations were preserved. See `VALIDATION.json`.
