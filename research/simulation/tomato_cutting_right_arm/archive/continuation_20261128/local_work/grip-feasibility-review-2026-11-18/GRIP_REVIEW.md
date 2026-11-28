# Natural cutting-grip feasibility review

This is an offline static review using the current medium knife and robot USD geometry. No Isaac simulation rollout, demonstration collection, learning, controller edit, physics change, or asset edit was performed. The rendered images show convex envelopes of actual meshes, not photographs or validated contact states.

## Findings

The robot has six independent hand controls: two thumb axes and four finger curl controls. Thumb IP follows 1.86× thumb pitch; each finger DIP follows 0.89× its MCP curl. The tested poses respect both independent and coupled joint limits. This limits how closely an extended human index posture can be reproduced.

A numerical arm-IK screen found endpoint solutions for every proposal at a horizontal knife-axis, vertical blade-plane pose, handle centre (-0.10, -0.78, 0.16) m. This proves only a numerical endpoint solution, not a collision-free arm trajectory or stable grip. Ten yaw seeds were screened per pose.

| Pose | Palm gap mm | Index/handle overlap inscribed radius mm | Thumb tip gap mm | Minimum hand height at flat knife start, mm |
|---|---:|---:|---:|---:|
| baseline: Existing successful pickup | 38.400 | 0.036 | 0.00 | 5.77 |
| A: Palm-supported wrap | 0.034 | 0.482 | 2.00 | -29.07 |
| B: Forward handle wrap | 0.264 | 0.529 | 2.17 | -29.07 |
| C: Index-guided wrap | 0.034 | 0.000 | 2.00 | -51.50 |

The overlap metric is the radius of a sphere inscribed in the intersection of convex envelopes; it is not PhysX penetration depth. Even the successful baseline has some convex-envelope overlap, so these results must not be equated directly with cooked contact geometry. Positive gaps are geometric separations, not force estimates.

## Candidate interpretation

- A: palm-supported wrap. Best starting point for the requested wrapped-handle appearance, but index overlap and thumb/middle/pinky gaps remain.
- B: the same wrap shifted 12 mm toward the blade along the handle. It does not resolve the contact gaps and slightly increases the index overlap.
- C: index curl reduced from 70° to 30°. No hand/knife envelope intersection detected, but the index tip is about 33 mm away from the handle; this is not a firm index-supported grip.
- No blade-envelope intersections detected in these proposals. This is not a complete collision or safety certificate.

## Before any collection or training

1. Agree on the visual target; A is the recommended geometric starting point, not an approved operating grip.
2. Refine palm, thumb and finger placement together to close required gaps without mesh interference. Evaluate actual collision decompositions and hand self-collision.
3. Plan how the hand gets into the wrap from a knife lying flat. Negative heights in the table mean the pose extends below the board-top plane and needs a different approach or a pickup-then-regrasp sequence; full board-footprint and continuous-path checks remain.
4. Validate endpoint arm/environment clearance, actual contact forces, resistance to slip/rotation, and cutting-like loads in an isolated physics experiment.
5. Only then collect new demonstrations of the approved movement. Repeat for short and wide knife geometry before claiming coverage.

The prior six-episode pilot demonstrates the earlier pickup, not these proposed grips. Existing policies and datasets remain unchanged. The known missing kitchen USD sublayer was not repaired.

## Preserved evidence

217 frozen baseline hashes verified before and after the review. candidate_review.json contains poses, coupled-limit checks, convex distance certificates, overlap results, arm solutions, and board-plane screening. review.py and finish_review.py reproduce this offline review.
