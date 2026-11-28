# Palm force-support repair — 22 November 2026

The previously rejected near-palm static force-support pose has an offline repair that clears the board. The sampled continuation to the palm target also passes. This is not yet a simulated palm-seating success.

## Change and evidence
The failed pose had a 2.563 mm palm–handle gap and no feasible hand-only gravity-support solution under the existing limits. Increasing thumb yaw restored support but collided with the board.

The selected alternative rotates the hand orientation +0.25 degrees about the knife-local Y axis, keeping the knife pose fixed and refitting the finger joints to the same contact targets. It passes strict hand-only gravity support and positive board-reaction feasibility, with 2.365 mm minimum robot/environment clearance at the replacement pose. No friction, force, torque, joint, contact or collision thresholds were relaxed. Four supporting fingers remain required. Palm force is unavailable until the existing stricter 0.1 mm contact-eligibility check permits it.

A smooth orientation interpolation into and out of the detour was sampled at eight subdivisions on each side. All 16 connecting samples pass full geometry, IK, finger support/opposition, strict force and board-support checks. Their minimum environment clearance is 1.291 mm, above the unchanged 1 mm offline planning threshold.

The remaining 40 quarter-segment samples to the palm target also pass. Together with the 106 previously verified prefix samples and initial pose, the assembled route contains 163 passing poses. Final palm–handle gap: 0.0500001 mm. Minimum environment clearance across the entire sampled route: 1.0557 mm. This is a small geometric margin, not a robustness qualification. The greatest neighboring hand-joint change is 0.03820 rad and arm-joint change 0.02613 rad; these are spatial differences, not timed speed guarantees.

Fourteen wrist alternatives were screened; all results, including rejected alternatives, are retained in search_results.json. The smallest tested passing Y-axis adjustment was selected. The contact-refitted samples do not prove every unsampled intermediate pose or contact dynamics feasible.

## Files
- search.py / search_results.json: bounded wrist search at the original rejected pose.
- bridge.py / bridge_results.json: entry and exit from the selected detour.
- tail.py / tail_results.json: remaining path to the palm target.
- repaired_sampled_route.json: combined offline candidate, explicitly marked non-executable and not native-validated.
- VALIDATION.json: numerical results and preservation verification.
- offline_validation.png: plotted diagnostic evidence, not an Isaac Sim screenshot.

## Preservation and execution scope
740 prior manifest entries were verified with no hash mismatches, covering baseline artifacts, the earlier acquisition work, ring-support results and the immediately preceding palm-transition work. Prior files were read only. All new files are in this directory. No simulator, training or demonstration collection was launched during this repair. Physics, safety limits and the baseline controller are unchanged.

## Remaining work
The previous native test acquired a supported four-finger grip on the board, but that measured hand/knife state has not yet been connected to this hypothetical route start. Reconstruct that native state and validate the joining motion before building an executable seating trial. A bounded native trial must then establish real palm load without losing finger support or exceeding the existing limits. Load transfer, lift, retention and cutting readiness remain unqualified for this new grip. Training remains unstarted.
