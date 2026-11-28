# Isolated onboard roll scope

No baseline, scene, physics, actuator gains/efforts, collision settings, or original safety thresholds may change. No training or demonstrations.

The acquisition and four-millimetre probe used an additional command-bias envelope of initial bias +/-0.01rad, with selected zero preload floors. That envelope is a probe controller choice, not a baseline joint/force limit. `plan_early_roll_bounded_native12.json` fails at its first rolled pose under this added envelope. `plan_early_roll_native12.json` passes41 points under the original motor/force/joint limits and the existing conservative acquisition joint-angle caps. Neither is native proof.

A new roll controller must use the authored force allocation as its target, not silently widen the previous probe. Preserve thumb pitch<=0.315, existing acquisition angle caps, original effort-derived preload bounds, positive ring preload<=0.028, hand/arm command steps<=0.02/0.04rad, original force caps4/8/4/4/4/4N, board0.65–4N, actor50N guard, joint speed3rad/s, knife velocity0.2m/s and1rad/s, established support-loss stop>0.2s, tracking2mm/0.02rad>0.2s, original corridor/IK/clearance checks, and45s segments. The planned knife reference must be fixed before execution; never recenter it on observed slip.

Preflight the entire loaded-force envelope and handover, monitor support throughout force redistribution, and reject rather than lift if palm support remains absent. A one-degree roll is not a firm grip, and reconstructed starts are not pickup-to-lift proof.
