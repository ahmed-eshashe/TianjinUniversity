# Guarded force-response diagnostic — contingency, not executed

Purpose: identify the measured effect of a small finger-command change on board support, knife drift, and the other supporting contacts. Static friction-cone allocations do not independently control the tangential forces observed in the native logs.

Use the same actual pickup and orientation sequence and qualify a supported stationary hold. Preserve the original controller file, physics/material/solver settings, force caps, support-loss timers, tracking stops, joint limits, and command-step bounds. Do not teleport or attach the knife. Do not train a policy or collect demonstrations.

Prepare an isolated command sequence from the measured held command. A diagnostic perturbation must fit inside the existing per-update command step and absolute command/preload bounds and pass both planned and measured loaded-clearance checks before execution. Begin with one 0.0002 rad finger-command step; do not enlarge it merely because its measured effect is small. Hold the wrist fixed. Keep the original tracking reference fixed throughout.

Measure the existing 20 Hz force windows, full contact/friction vectors, actual joint states, knife pose/velocity, and palm gap before, during, and after each perturbation. A separate return step restores the prior command within the same step bound. Require a new stable hold before another pulse. Record hysteresis and all changes in other contacts; do not infer causality from correlated controller motion.

Keep all existing runtime stop checks active. Abort the sequence on support loss, excessive drift, a clearance failure, or a force/command limit. Do not relax the current 0.65 N inward-motion gate to obtain a passing result. No inward progression occurs during this diagnostic.

Any response estimate is a local diagnostic, not a trained policy or a general model. It may inform a separately validated bounded feedback correction, but cannot establish a firm grip or authorize a lift.
