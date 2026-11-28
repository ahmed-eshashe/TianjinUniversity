# Candidate A refinement — 21 November 2026

Candidate A was refined in an isolated directory. The frozen controller, scene assets, physics parameters and earlier recordings were not edited. No demonstration collection or training ran.

## Result

The geometric fit improved, but the grip failed its first native gravity-only endpoint hold. It is not ready for a pickup-to-wrap rollout, cutting-load test, collection or training.

| Surface | Original candidate A gap (mm) | Refined gap (mm) |
|---|---:|---:|
| palm | 0.034 | 0.172 |
| thumb | 1.998 | 0.303 |
| index | 0.000 | 0.167 |
| middle | 2.333 | 0.151 |
| ring | 0.592 | 0.150 |
| pinky | 10.718 | 0.149 |

Original index geometry overlapped the handle; its zero gap was not valid contact. The refined pose has no positive handle intersection radius above 1 µm and no cross-digit envelope intersections in the tested pairs. Adjacent joints/palm internal geometry is not covered by the cross-digit check. Independent and coupled joint limits and endpoint arm IK passed. These checks do not prove full-body continuous clearance.

## Native test

Reused the baseline actor’s native setup, physics parameters, actuator parameters, camera code and observation guards. Only the test initialization and motion sequence were replaced in the separate launcher. The hand and knife were initialized in the proposed endpoint; fixed joint targets were held with the original arm gravity compensation. This is not a pickup or regrasp demonstration.

The unchanged 50 N windowed contact guard stopped the simulation at 0.066146 s; thumb–knife windowed pair load reached 58.374 N. The preceding observation showed about 3.44 mm handle-relative slip and 6.21° rotation. The intended three-second hold did not complete. No external cutting-like load was applied.

The original hold_result.json maximum excludes the stopping sample because observe() raised first; VALIDATION_SUMMARY.json incorporates stop_state.json. This avoids reporting the earlier 20 N value as the test maximum. Raw contact forces must not be compared directly to the windowed pair-force threshold.

The initial render was visibly stale before the first physics step and is not evidence of the initialized grip; use the pose/reset logs and final render. The final render depicts a stopped failed test, not successful holding. Native process exit 0 indicates clean shutdown, not task success.

## Transition screen

A 21-point linear interpolation between the saved pickup grip and refined A, assuming a stationary lifted knife, produced hand–handle envelope intersections up to 6.07 mm inscribed radius. It is rejected as a proposed route. It was never executed in physics. Board-plane clearance remained positive and no blade intersection was detected, but these facts do not make the route feasible.

## Next engineering work

Retain A as the visual target. Develop staged contact establishment with force feedback in the isolated experiment, without increasing the force limit or changing friction/physics to force a pass. Resolve the startup transient before testing disturbances. Plan a contact-preserving regrasp with explicit support/contact scheduling; do not use direct joint/pose interpolation through the handle. Repeat native hold and load tests only after a concrete revised approach. Only then revisit demonstration collection.

The failure does not prove that A is impossible. It shows that geometric near-contact and a fixed-target initialization do not establish a stable firm grip with the current setup. The root cause of the transient is not yet isolated.

## Files and preservation

polished_candidate.json: refined pose and independent geometric witnesses. endpoint.json: initialization and IK. transition_screen.json: rejected diagnostic path. native_endpoint_hold/: executed source, configuration, reset audit, stop state, result and images. native_hold.log: native run log. 217 frozen baseline hashes verified unchanged after the work. The known kitchen asset warnings remain unresolved.
