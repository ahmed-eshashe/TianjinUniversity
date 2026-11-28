# Initial palm acquisition review — 22 November 2026

A different initial grasp is now geometrically and quasistatically feasible in the offline model. It has not been acquired in Isaac Sim. The baseline successful pickup is preserved; this is a separate candidate for acquisition before the first lift.

## Selected endpoint

Family 315 is a hand wrap rotated −45 degrees from the earlier palm target, with finger posture refitted to the actual cooked handle. The selected knife orientation is 60 degrees from its original resting roll, at handle centre x = −0.10, y = −0.70 in the existing project coordinates. These are offline target poses, not object pose writes or an instruction to spawn an unsupported knife.

Actual arm forward kinematics confirms palm, thumb, index, middle and ring gaps of approximately 0.050 mm, no handle overlap, and 25.17 mm minimum hand-to-blade separation. The conservative lower bound on right-arm/hand clearance from the actual board and counter is 11.97 mm. Full cooked robot self-intersection checks and right-body environment triangle checks passed.

The conservative static force model supports gravity with palm and all four fingers inside the existing torque and modeled contact-force limits. One minimum-load solution predicts palm/thumb/index/middle/ring normal forces of 0.765, 2.664, 1.732, 0.300, 0.300 N. The maximum common minimum support in that model is 0.418 N. These are computed forces, not sensor measurements or validated force commands.

The selected endpoint would not remain in this tilted orientation without finger support. Do not initialize the knife there and treat it as an acquired grasp. The initial table-supported acquisition and roll into this pose must be established first.

## Search and rejected alternatives

Seven different hand-wrap families were fitted with palm plus thumb/index/middle/ring near-contact. The original wrap was also evaluated at 1,440 board-supported positions/orientations and rechecked with five IK starts per collision-clear pose. No original-wrap endpoint passed. The quarter-turn family (90 degrees) produced ten intersection-clear endpoints but failed the 1 mm clearance margin (about 0.49 mm) and the gravity-support model. Those targets are rejected.

The 270-degree family produced 31 endpoints passing clearance and gravity screening. The 315-degree family produced nine such endpoints; one additional endpoint failed clearance. This gives 40 sampled endpoint configurations across two promising wrap families, not 40 acquired grasps. Seven geometric stable resting orientations of the knife were separately enumerated; none of the tested direct final palm wraps at those resting orientations passed the complete endpoint screen. These finite searches do not prove that all other initial grasps are impossible.

Nine focused axial/contact adjustments around the 90-degree family failed the hand/contact/board screen. Diagnostic LP relaxations were used only to understand rejection; no relaxed condition was accepted, and no physical parameters were changed.

## Acquisition-path experiments

The starting pose for these path proposals is a hypothetical table-supported counterpart of the preserved run54 finger grip, refitted offline at the new placement. It is not a native-acquired pre-lift state. The original first route at y = −0.82 failed its initial IK check; y = −0.70 passed starting reach and environment-intersection screening. Subsequent samples constrain all four distal contacts, handle nonpenetration, blade clearance, gravity support, arm corridor and right-body environment intersections.

| Route | Last fraction | Last board gap (mm) | Best passing palm gap (mm) | Sampled palm endpoint reached |
|---|---:|---:|---:|---|
| route_family_270_endpoint_2.json | 0.15 | 0.998178 | 30.067 | False |
| route_family_270_endpoint_2_buffered.json | 0.20 | 1.199831 | 29.154 | False |
| route_family_315_endpoint_1.json | 0.30 | 0.996430 | 28.855 | False |
| route_family_315_endpoint_1_buffered.json | 0.85 | 11.584130 | 10.696 | False |

Buffered variants target 1.2 mm board clearance during optimization while retaining the same 1 mm acceptance threshold. This increases the numerical planning margin; it does not relax a safety limit. The resumed 315 buffered route retains its earlier passing prefix and replans from the first failed sample.

Even passing sampled poses would not qualify a continuous motion: inter-sample collision, contact continuity, command steps/velocities and native force stability must also be verified. No native route was launched. No reference was reset or recentered.

## Next work

Use the selected endpoint as the target for a contact-preserving pre-lift acquisition planner. Resolve the intermediate clearance/contact problem by changing the approach and roll/seating timing, then validate every segment and the initial establishment of four-finger support on the board. Only after those checks pass should a fresh isolated native trial form the grip, establish the original retention reference before first load transfer/lift, and test the hold under unchanged guards. Do not treat a tilted target as a stable unheld reset pose, or bypass the existing lifted-grip reference.

## Preservation and artifacts

Baseline, physical parameters, safety thresholds, previous controller/results and recordings are unchanged. Hash checks cover the 217-file frozen manifest, 235 prior ring-support artifacts, and 34 prior palm-review artifacts. All new scripts and results are in this directory. No training or demonstration collection occurred.

The offline USD loader repeats the existing missing kitchen metrics-assembler sublayer warning. No scene repair or settings change was made. Board/counter mesh data and saved cooked robot/knife colliders were available and used. Coordinate quantities follow the existing project convention; USD metersPerUnit remains unchanged.

Read selected_endpoint_verification.json, qualified_family_315.json, qualified_family_270.json, the route JSONs, and VALIDATION.json for reproducible numeric evidence. selected_palm_grip.png is an offline collision-geometry illustration, not a simulator screenshot.

## Final transition findings

The buffered 315 route passed its sampled geometry, gravity, arm and intersection gates through fraction 0.80 (10.696 mm palm gap). The next sample at fraction 0.85 had 8.204 mm gap but failed the finger-only static equilibrium model. A separate model including only the existing board normal reaction also failed at that pose. The board check used exact lowest knife vertices, zero board friction contribution and a conservative 0.05–4 N board reaction planning range; no simulation setting was changed.

A timing probe held the finger arrangement fixed while completing the knife roll. Its first four samples passed the independent actual-FK, full self-collision and conservative environment-clearance audit. The final sample collided: right arm link5 intersects the board. Therefore this roll branch is REJECTED. All twelve tested alternative IK seeds at the same final hand pose also failed intersection screening. This finite branch search is not a proof that every alternative arm motion is impossible.

A dependent seating probe produced only its rejected initial sample. Its output is invalid because the predecessor roll pose collides; see late_seating_rejection.json. The launcher now explicitly rejects this predecessor before the seating loop, and predecessor_guard_validation.json confirms that rejection. No native trial was launched.

Straight interpolation of the original first two sparse nodes caused about 0.030 mm ring-finger/handle overlap at the first quarter sample. Refitting the finger joints corrected the three tested intermediate hand-geometry samples, with joint adjustments below 0.0081 rad. This fixes those samples only; it is not a full force, full-body or continuous-path qualification. See interpolation_audit.json and first_segment_refit.json.

The approach is therefore still unresolved. The next planner must account for force feasibility and elbow/board clearance together, and refit/check the in-between contact motion. The endpoint is a useful new target, but is not an achieved palm-supported pickup.
