# Recorder finalization v2 — fixed and validated

18 November 2026. New isolated tool version; old tools and recordings preserved.

## Root cause and fix
The installed SimulationApp.close shutdown path can terminate the process immediately through Kit fast shutdown, bypassing an outer Python finally. The earlier finalizer depended on that finally block.

The new native_child.py retains the validated recording-only instrumentation and removes reliance on that ineffective finalizer. supervise.py starts the child as a separate process, waits for its exit, and calls finalize_archive.finalize from the surviving parent. The actor, physics, camera settings, success criteria and shutdown settings are unchanged. AST checks still verify that the only in-memory actor modification is the recording function.

The finalizer rejects nonzero exit, actor failure, missing success/terminal hold, incorrect output binding, wrong joint order/configuration, missing or temporary frames, bad timing/command/action data, and missing terminal observations. It checks all frames with allow_pickle=False. It writes a per-frame SHA-256 completion manifest, flushes it, then atomically writes complete=true/success=true metadata and flushes the directory. Any rejected archive stays incomplete. An interruption between manifest and metadata requires investigation; automatic recovery/overwrite is deliberately not implemented. Completion describes the verified archive and saved successful actor result, not a separate physics qualification.

## Validation
Ten isolated subprocess tests passed, including an os._exit(0) child that bypasses Python cleanup and is correctly finalized by its parent. Failed exit, missing result, actor failure, missing frame, pending temporary file, wrong output binding, missing terminal data, and broken command continuity were rejected; overwrite of a finalized archive was refused. Fixtures were temporary and removed.

One fresh native validation used the previously successful short-knife DEVELOPMENT placement. It completed the unchanged pickup/hold and exited successfully. The surviving supervisor validated 613 frames and wrote complete=true and success=true. All frame hashes and the manifest hash were independently rechecked afterward. See validation_report.json, child_exit.json, offline_tests.json, and finalization_check_on/recording/metadata.json.

This run is validation evidence only, not a pilot/training episode. Medium/wide physics equivalence had already been checked; this run validates the shared shutdown/finalization path. There is no claim of power-loss fault injection, perfect camera latency, or general deterministic simulation.

## Preservation
All 2,068 pre-existing native-validation files match their before hashes. All 217 frozen controller/tool/configuration files still match. The older incomplete metadata remains unchanged, including its historically incorrect completion state; it is not retroactively promoted. No six-episode collection or training was started. The missing kitchen sublayer remains unchanged.

## Entry points and future use
- finalize_archive.py: reusable post-exit finalizer; must be called by a supervisor after waiting for its own child and binding the expected output directory.
- native_child.py: same validated recording and camera-diagnostic instrumentation, with no cleanup-finalization dependency.
- supervise.py: the successfully tested launcher, intentionally pinned to this single development validation. It refuses an existing output; do not rerun it expecting overwrite or pilot collection.
- test_finalization.py: independent synthetic/subprocess regression tests, no native physics.

Do not use the old pilot_launcher.py execution path for future collection: it retains the obsolete finally-based finalization and is preserved as frozen history. A future authorized pilot launcher should use this tested supervising lifecycle, bind each prospective case/output separately, and retain preflight/resource safeguards. No prospective pilot execution is enabled by this completed validation.
