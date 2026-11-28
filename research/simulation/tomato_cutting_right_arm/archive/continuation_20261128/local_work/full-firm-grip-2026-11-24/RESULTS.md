# Knife grip continuation — current verified result

Full firm palm grip has **not** been achieved. No training or demonstration collection has started.

`native_recruitment_10` passed the isolated, board-supported five-finger acquisition stage: three seconds of opposed thumb/index contact with thumb, index, middle, ring and little finger loads above 0.3 N. Maximum knife displacement from the original fixed reference was 0.740 micrometres. Final forces were thumb 1.699 N, index 0.461 N, middle 0.700 N, ring 0.497 N and little 0.481 N. Palm force remained zero.

The fingers remain open during approach; ring/little closure starts after reaching the handle and the validated wrist-clearance reposition. Adaptive thumb pressure, bounded within the isolated target range 0.6–2 N and original joint/force limits, resolved the sliding observed in trials08/09. Original actor functions, runtime physical settings and preserved file hashes passed verification. Results are frozen separately in native_recruitment_10_hashes.json.

The static shift12 palm-contact target passes full-robot geometry, force feasibility on the board and in air, and loaded geometry with palm0.35 N/fingers0.4 N margins. This is an offline candidate, not a native firm-grip result. The direct rolling connection fails early force feasibility; the diagnostic requires excessive forces, so it is not executed. A staged inward-before-roll path is under investigation.

Native_inward_01 passed the stationary handover but stopped at the original4N board-load limit (4.002N), after0.37mm commanded inward movement. Actual wrist motion lagged substantially. It had one50ms index-force dip; no sustained support-loss stop. The recording is preserved and frozen. Native_inward_02 is testing reduced pressure, more opening room within original joint caps, and an earlier3N advancement pause. It has not yet qualified inward movement.

The revised staged palm route passes96 sampled nominal/force/loaded-geometry checks,95 interpolation checks, and board-footprint checks. It advances the hand before rolling, seats the palm at54degrees, then completes the60degree roll. It remains offline only.

A reconstructed-grip diagnostic launcher is prepared separately to speed controller investigation. It restores recorded joint positions, commands, knife pose and velocity; initial joint velocities are zero because full joint velocities were not recorded, and the contact solver starts cold. A fresh native three-second support qualification is mandatory. Such a diagnostic does not qualify an end-to-end pickup; the final candidate must run from the original open-hand start. No reconstructed-grip trial has launched yet.

The baseline, physics and safety limits remain unchanged. Palm contact, supported load transfer, lift and cutting qualification remain outstanding.
