# Pre-lift palm seating investigation — 22 November 2026

The isolated starting-grasp test passed in Isaac Sim. Palm-supported pickup is not yet achieved.

## Native result
`native_pre_lift_start_01/pre_lift_probe_result.json` passed: original vision approach, closure and balance followed by isolated ring recruitment produced three seconds of simultaneous thumb/index/middle/ring support while the knife remained on the board. Final hold minimum loads: thumb 2.346 N, index 1.407 N, middle 1.096 N, ring 0.628 N; board support at least 1.028 N. Palm load remained zero. Maximum probe fixed-window contact load was 2.905 N.

The probe deliberately stopped before retention latching, load transfer or lift. Original actor `result.json` therefore reports full-pickup success false and exits 1 by its existing success-based exit rule. The custom probe result passed, outputs finalized, and no failure.txt was produced. This is one starting-grasp test, not a repeatability or cutting qualification.

## Offline seating proposal
Relocating the hypothetical knife placement 5 cm in world Y, adjusting thumb yaw/pitch and adding a small wrist-orientation detour produced 38 individually passing sampled poses ending with approximately 0.050 mm palm gap. Full cooked geometry, arm IK, joint bounds, four-finger contact/opposition, hand-only gravity support and positive board reaction were checked. Strict force checks exclude contacts more than 0.1 mm away, so the palm cannot provide support prematurely. Ring approaches its physical 1.6 rad bound; a small final wrist adjustment keeps it near 1.589 rad.

Denser quarter-segment checking rejected the proposed connection: 106 samples passed, then segment 26 at fraction 0.75 failed strict hand-only gravity-wrench feasibility, with palm gap 2.563 mm. Geometry itself passed with about 2.096 mm minimum environment clearance. Tested positive thumb-yaw adjustments restore force feasibility but intersect the board; negative adjustments remain force-infeasible. Thus the 38 passing nodes are NOT a validated continuous path. This rejection does not prove that every possible board-supported path is impossible.

Earlier dense refinements corrected small pinky intersections and undefined near-zero contact normals using bounded local root/contact adjustments; no thresholds or limits were relaxed. Saved failed attempts remain available.

## Preservation and scope
All 576 checked manifest entries matched their prior hashes. Original actor functions and original approach/closure/balance sequence prefix are unchanged. Runtime knife materials and solver audit match run54 exactly. Launch arguments differ only in output directory and initial dx/dy. Isolated hooks change only placement calibration and ring recruitment before lift. No old retention reference was reset. No training or demonstration collection occurred. Diagnostic telemetry and images were saved separately here.

## Next work
1. Repair the dense-route force gap near segment26 using a wrist/knife orientation detour that retains board clearance and the same contact/force limits; test its connecting samples as well as endpoints.
2. Reconstruct the acquired native starting hand/knife pose and bridge it to the planned route. The current route starts from a hypothetical board-supported counterpart of an older lifted pose; passing native finger recruitment does not establish this bridge.
3. Only after these checks pass, implement and validate a bounded, contact-monitored pre-lift seating trial. Validate actual palm load and all supporting fingers before any load transfer; retain existing abort limits.
4. Qualify lift and cutting-relevant retention separately. Training remains blocked and unstarted.

`native_pre_lift_start_01/final_review.png` is an actual simulator image. `planned_palm_seating.png` is an offline geometry illustration, not a native result.
