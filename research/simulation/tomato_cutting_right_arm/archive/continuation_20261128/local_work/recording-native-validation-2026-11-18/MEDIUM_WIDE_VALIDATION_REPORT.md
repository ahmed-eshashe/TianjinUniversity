# Medium and wide recording validation — 18 November 2026

## Outcome
All four authorized native runs completed successfully. Each recording-on run exactly matches its recording-off partner in the FULL saved trajectory JSON. However, archive finalization FAILS: both recording metadata files remain complete=false. Do not start collection or training until that lifecycle issue is corrected and validated. Do not retroactively relabel the files.

| Family | Native off/on success | Identical trajectory samples | Recorded frames | Maximum fixed-window load, both runs | Actor seconds off/on |
|---|---|---:|---:|---:|---:|
| medium | Pass / Pass | 2512 | 619 | 43.76901 N | 382.15 / 469.87 |
| wide | Pass / Pass | 1697 | 415 | 29.96671 N | 255.04 / 323.03 |

## Validated scope
Existing development placements were reused: medium open_thumb_reused_diagnostic01 and wide validation_wide_face0_01. Historical grasp, neutral-start and scene files were byte-identical to their v52 counterparts. Off/on settings matched except output path and record_demo. No prospective pilot placement was used.

Full saved trajectories match across all stored fields, including joint positions, commands, knife/body poses, contacts, support and phase timing. This does not inspect all internal solver state between logged samples. Both knives completed the unchanged unsupported hold; no force/safety limit was raised.

All 1,034 saved frames passed cadence, finite state/command, continuity, action-bound, action-label and RGB-hash checks. Camera counters advanced, the physics-step counter and cached joint/knife poses did not change during reads, and phase-entry held-state repeat depth was identical. These are scoped update/stability checks, not a calibrated zero-latency camera guarantee.

## Finalization defect and correction to earlier reporting
The outer Python finally block is intended to call Recorder.finish after actor execution. Native app shutdown did not produce that completion update: metadata remains complete=false with frame counts 619 and 415. Successful result.json and process exit are independently present. Shutdown bypassing the outer finalizer is a likely explanation, not a proven internal control-flow diagnosis. This is a recorder lifecycle problem, not a grasp failure.

The previous short recording metadata also has complete=False. Earlier prose describing successful complete recording metadata was incorrect; successful native result and valid frames are established, but recorder completion is not. This report supersedes that statement. Original metadata is preserved.

Recommended fix in isolated recording infrastructure only: finalize and flush before native app close, or use a separate supervising finalizer with strict result, frame, manifest and exit validation; add an abrupt-exit negative control. Validate without changing controller decisions or physics. No fix or additional run was executed as part of these completed pair checks.

## Integrity and limits
All 217 frozen files still match. No pilot runs directory exists; no training ran. All validation child processes exited. The missing kitchen metrics-assembler sublayer remains unresolved and unchanged.

One pair per family is not a general determinism/statistical-equivalence result. Recording-on includes phase-entry repeat-image diagnostics, so runtime differences are not an isolated disk-writer overhead estimate. Recordings are validation evidence, not an automatically eligible training dataset.

## Evidence
remaining_validation_plan.json, remaining_validation_status.json, remaining_dependency_comparison.json, remaining_validation_summary.json, per-family *_comparison.json and *_frame_audit.json, plus medium_off/on and wide_off/on outputs/logs.
