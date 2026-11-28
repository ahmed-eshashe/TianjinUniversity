# Six-episode demonstration pilot — 18 November 2026

Completed all six frozen development-pilot placements with no retries, substitutions, training, or controller/physics tuning. All native processes exited successfully; all archives passed post-exit finalization and the subsequent read-only audit.

| Knife | Face | Frames | Maximum contact load (N) | Result |
|---|---:|---:|---:|---|
| short | 0 | 565 | 30.98 | Pass |
| short | 180 | 612 | 41.30 | Pass |
| wide | 0 | 421 | 27.09 | Pass |
| wide | 180 | 409 | 38.83 | Pass |
| medium | 0 | 528 | 30.85 | Pass |
| medium | 180 | 590 | 44.93 | Pass |

Total: 3125 RGB-D/action frames at 20 Hz, with native 640×480 images and 13 controlled joints. Each episode includes approach, closure, lift, and 60 hold frames; final unsupported hold exceeded 3 seconds.

## Validation

- Every NPZ checksum and completion-manifest checksum matched; result and configuration hashes matched.
- All archives finalized complete=true and success=true, with contiguous 96-physics-step recording cadence and continuous action targets.
- Every RGB frame matched its camera audit hash; frame counters advanced, physics time aligned, and recorded cached physical state stayed unchanged during image reads. Depth validity masks matched and repeat-read depth differences were zero.
- Runtime configurations exactly matched the frozen base plus prescribed pilot placements, recording enabled, and separate output paths.
- 217 frozen file hashes matched. All six executed actor sources matched the original AST outside the recording hook.
- All 2,068 previously inventoried historical files remained byte-for-byte unchanged.

## Scope and next boundary

These six episodes are development demonstrations, not independent generalization evidence or an adequate training corpus by themselves. No training started. Before training, review representative imagery and action semantics, define native-resolution preprocessing and episode-level splits, and agree on the larger collection/training plan.

The previously missing kitchen sublayer remains unresolved and was not edited. Camera checks do not independently establish exact render latency. The supervisor validates archive integrity and selected saved success criteria, not a separate physical replay of every controller guard.

Machine-readable details: validation_report.json, historical_preservation.json, controller_preservation.json. Each episode folder contains its result, configuration, executed-source provenance, camera log, frames, and completion manifest.
