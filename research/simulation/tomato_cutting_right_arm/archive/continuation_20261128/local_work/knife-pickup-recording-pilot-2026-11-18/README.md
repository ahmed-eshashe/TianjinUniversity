# Isolated right-hand recording pilot — prepared, NOT executed

18 November 2026. No native simulation, demonstration collection, training, or controller/physics change was performed. All files here are separate from v52/v53.

## Contents
- `recorder.py`: bounded per-frame compressed NPZ recording, atomic frame/metadata replacement, explicit incomplete/complete state, no overwrite, shape/timing/action validation and disk/RAM reserves.
- `pilot_launcher.py`: dry preparation by default. Explicit `--execute` is required for a future authorized collection; do not use it yet. Only one specified episode runs, never an automatic campaign.
- `fresh_test_manifest.json`: despite the inherited filename, all SIX rows are development_pilot, NOT final tests. Seed 2026111801. One short/wide/medium knife on each of faces 0 and 180. 49 proposals screened, 43 excluded. Placement values and geometry/IK evidence are stored per case.
- `workspace_screen_audit.json`: every accepted/rejected proposal. Exclusions use existing board, preshape and corridor checks plus 5 mm / 2 degree proximity rejection against historical manifests and recognizable actual dataset configurations. Historical scene names not recognized by the family mapping are not exhaustively covered; these are development cases, not a claim of independent generalization.
- `prepare_screen.py`, `screen_source.py`: offline USD/IK screen adaptation. No AppLauncher, physics or training. The copied `EVALUATION_PLAN.json` supplies the inherited geometric-screen description only; its older evaluation counts/claims do not define this pilot.
- `freeze.json`: hashes of the original contract files, v52 top-level code/config/scenes, learned selector weights, visual checkpoint, neutral start, screen references, pilot manifest and recorder/launcher. This is not a complete transitive USD asset lock; external USD references still need preflight.
- `offline_validation.json`: 26 passing offline checks, including synthetic roundtrip, invalid depth mask, timestamp, rejected bad cadence/command discontinuity/out-of-bounds/nonfinite command, overwrite protection, incomplete status and two existing frames from each of 18 old archives. Test copies were temporary and removed; originals unchanged.
- `launcher_validation.json`: six successful dry preparations, syntax compilation and AST equivalence outside save_demo_observation. No runs directory was created.

## Recorder semantics
The original actor is read and executed only if --execute is passed. Its single save_demo_observation function is replaced in memory; every other AST node must match the original. Original __file__ and working directory remain v52 so original asset paths resolve. Existing record_demo calls are retained in both main and selected wide tick functions. Original demo list remains empty; the new recorder does not accumulate a complete episode in RAM.

Frames contain RGB, depth (original dtype), depth-valid mask, q/qd, previous and applied next target, action, phase, pre-step index and sim_s. Current camera reads render but do not intentionally advance physics. The physics index is a capture-request timestamp, NOT a verified sensor exposure timestamp; freshness/latency is not certified offline. Existing camera audit captures extrinsics/intrinsics periodically; a complete camera-preprocessing contract still needs validation before training.

Data is atomically committed one frame at a time. Metadata remains complete=false during capture. Normal launcher unwinding marks completion and saved success, or failure if no successful result exists. Hard interruption leaves incomplete metadata. A future loader must require both a successful native result and complete recorder metadata, then independently validate all frames/counts/terminal hold; complete=true alone is not eligibility.

For future runs, instrumented_actor.py and recording_provenance.json identify the executed source. The actor's original source.py and source_hash fields still identify the unchanged original reference; do not mistake them for full instrumentation provenance.

Resource guards reject recording below 10 GiB free disk or 8 GiB available RAM. They are checked when appending, not an early guarantee that simulator startup will fit. Native startup and frame-write peak-memory/time checks remain required. Per-frame archives bound memory but do not solve total disk capacity.

## Gates still required BEFORE collection
1. Resolve or explicitly assess the USD warning: the kitchen references missing `SubUSDs/textures/UnitsAdjust-238947e75d6c04db8e8a7b24e401cb90.metricsAssembler`. Offline screening completed but cannot certify that skipped layer is harmless. No assets were edited to suppress it.
2. Verify complete external scene dependencies and current hardware/disk/RAM reserves; no concurrent simulator/trainer.
3. Review the prepared instrumentation and pilot manifest, then obtain collection authorization. Current user authorization explicitly excludes collecting demonstrations.
4. Before the six new pilot cases, run an authorized recorder-on/off DEVELOPMENT regression for each family to measure timing, rendering freshness, command and outcome equivalence. Offline AST equivalence is not a native dynamics equivalence result. Retain all attempts separately.
5. Run one pilot episode at a time; inspect success/failure, phase coverage, frame freshness and synchronization, rates, bytes and peak resources. Stop on safety failure or resource exhaustion; never replace failures silently.
6. Do not train from these data until preprocessing, phase labels, eligibility and separate student execution have passed their own checks.

## Safe dry preparation example
Use `/home/omen/miniconda3/envs/isaaclab_6/bin/python pilot_launcher.py --case recording_pilot_short_face0_00` from this directory (or use the absolute launcher path). Omitting --execute verifies hashes, prepares configuration and compiles instrumentation without importing Isaac or creating run output. The six cases have already passed equivalent offline preparation.

## Scope
Original controller algorithms, physics constants, contact criteria, force limits and source files are unchanged. The pilot deliberately uses existing record_demo functionality through isolated instrumentation. No online safety, camera synchronization, native reproduction, or policy-learning success is claimed by these offline checks.
