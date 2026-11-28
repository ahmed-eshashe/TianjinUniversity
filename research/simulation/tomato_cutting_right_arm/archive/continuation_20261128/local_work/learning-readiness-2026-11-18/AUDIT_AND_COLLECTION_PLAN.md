# Right-hand knife pickup: learning-readiness audit and collection plan

Date: 18 November 2026 (Asia/Shanghai). Status: audit complete; NOT ready to start training. No training, simulator episode, controller edit, physics edit, or data collection was executed for this audit.

## 1. Existing data
The machine-readable `data_inventory.json` records absolute paths, SHA-256 hashes, archive array headers, configuration/metadata, timing checks, command continuity, and sampled image statistics. `audit_data.py` and `audit_images.py` reproduce these read-only inspections. Searches covered the original right-hand workspace and `/home/omen/Documents/Codex/experiments`; the publishing archive was not counted as additional independent data. Other arbitrary filenames/formats may exist; this is an inventory of the discovered demonstration format, not a claim that every possible binary file was semantically inspected.

All 18 discovered demonstration archives are in `vision_knife_pickup_20261113_v32`. They have distinct byte hashes, total 0.732 GiB compressed, and contain 5,354 recorded samples. Different hashes do not establish independent placements.

| Group | Archives | Saved successful episodes | Intended use now |
|---|---:|---:|---|
| datasets/teacher_v01 | 2 | 0 | Incomplete/unsuccessful historical diagnostics; exclude from positive imitation |
| datasets/teacher_v02/train_* | 12 | 11 | Historical short-knife training data; useful for loader tests, not v52 demonstrations |
| datasets/teacher_v02/validation_* | 3 | 2 | Historical validation; preserve original split |
| runs/pickup18_control20 | 1 | 1 | Successful unsplit development recording; do not assign to a fresh test set |
| v53 qualification | 0 motion archives | 12 successful diagnostic runs | Frozen historical regression evidence, not complete motion-learning data |

The 14 successful historical recordings contain 4,741 samples before startup filtering. The established teacher_v02 set has 11 train and 2 validation successes; its other two recordings lack a success result and are excluded. Four archives overall have success=false metadata and no result.json. Missing results must not be interpreted as successful termination.

Archive schema: sim_s, RGB, depth, q, qd, previous_target, target. The sampled representative old format is RGB uint8 at 240x320, depth float16 at 240x320, and 13-dimensional float32 joint/command arrays. All 18 archives pass finite state/command checks, uniform 0.05 s timestamp spacing, previous_target-to-preceding-target continuity, and historical action bounds (arm 0.04 rad; hand 0.02 rad per update). Image checks sample up to five frames per episode; they do not certify every frame, camera freshness, or observation/action alignment. Historical audit requires discarding pre-0.5 s startup frames because a stale rendered pose was observed.

v33 also contains 60 RGB/depth pairs in head_images_v01 and 192 in head_images_v02, plus nine versioned grasp_data*/labels.npz sets and metadata. These are perception/target datasets. Versioned labels are not nine independent image collections, and static image labels are not temporal motion demonstrations. Existing visual models can remain frozen for the pilot; no perception retraining is proposed.

Existing student_v01 and student_v02_settled checkpoints and trainer code are present. Their live validation failure files include a knife/board contact stop and thumb blade/unknown-knife contact. Do not restart them as an accepted learned controller. Checkpoints were not deserialized or executed in this audit.

## 2. Current code readiness
Reference: v52/actor_guarded_approach_v02.py, pickup_criteria.json, selected sequence/controller modules, scene/calibration files, visual checkpoints; reference evaluation v53.

- Existing --record-demo hook samples immediately before submitting the upcoming command and advancing physics. It stores current q/qd and RGB-D, previous command, and the clipped next command.
- Physics is 1920 Hz. At configured 20 Hz, control_stride is 96 physics steps. The final `if not update_command: target[:]=last_command` restores ALL targets, including the arm, between updates. This is present in both the main tick and dynamically selected wide controller. Thus static inspection supports a 20 Hz zero-order-held command interface; runtime capture must still confirm it.
- Action is next_target minus previous_target, radians, for seven arm and six independent hand joints. Preserve the exact joint_names mapping; passive followers are not independent actions.
- Joint drives and gravity compensation remain below the learned action interface. Imitation of target increments does not imply learning low-level torques.
- Phase/contact decisions are informed by simulator measurements. This is a privileged expert; a student using images and proprioception must infer contact conditions from its own observations. State this information gap explicitly.
- The active actor asserts `not args.policy`. Embedded older policy branches are therefore not an operational v52 student launcher. A separate evaluation entry point must be designed and verified before learned rollouts, leaving v52 frozen.
- Current recorder uses 640x480 RGB and float32 depth. Old student preprocessing assumes a 240x320 input and crops pixels [48:208,48:272]. Applying that unchanged to current full-size images would select a different region. Define a matched resize/crop/intrinsics contract before training; keep raw observations immutable.
- Existing recorder accumulates images in a Python list and stacks/compresses at episode end, creating peak-memory and crash-loss risk. At native resolution RGB+depth alone is ~2.05 MiB/frame, ~41 MiB/s at 20 Hz: a 30-second episode is ~1.20 GiB uncompressed before temporary copies and diagnostic traces. This is arithmetic, not a measured compression forecast.
- Metadata lacks explicit phase and image capture timestamps in each training row. These need a separate recording sidecar or an independently validated exact step-based join, not nearest-frame guesses. Existing trajectory samples are post-step and cannot simply be treated as pre-action observations.
- Existing trainer uses full-sequence image computation and a hard-coded 6.5 s auxiliary contact target. Variable v52 preshape/closure timings make that label unreliable. Do not reuse this trainer unchanged; future auxiliary labels must use actual events or omit that objective. Full-sequence GPU memory also needs bounded profiling.

## 3. Proposed learning contract (not yet implemented)
Initial task: reproduce the complete contact-only pickup within the existing three-model/two-face reachable domain. No cutting, unseen knives, altered dynamics, extra force, or broadened action bounds.

Actor inputs: current RGB-D with validity mask, settled initial RGB-D memory, q, qd, previous commanded target and previous action. Recurrent state is permitted. Baseline excludes exact object pose, knife family/rest-face labels, simulator contact buffers and expert phase. Such fields may be stored in a separate diagnostic/label group inaccessible to the actor loader. If a future force-informed policy is desired, define realistic sensor channels and compare it as a separately declared model.

Actions: 13 target increments at 20 Hz, existing clipping and joint limits unchanged, with identical drive/gravity-compensation handling. Log requested and applied targets if any safety intervention changes them. Stops and success assessment remain independent of the policy. No fallback expert assistance may be counted as autonomous student success.

Each episode requires:
- ID, split, placement seed/proposal, model/face as environment metadata, episode status and failure reason;
- exact source/configuration/checkpoint/asset hashes and resolved dependency paths, software versions and joint order;
- pre-step physics index/time, image capture time/index, q/qd, previous target, applied next target and action;
- raw RGB/depth, depth validity convention, camera intrinsics/extrinsics and declared preprocessing;
- separately stored phase transitions, contact/force/support/slip metrics and termination evidence;
- completeness checks, frame count, manifest/hash and explicit successful-close marker. Partial files remain partial.

## 4. Collection stages and split plan
### Stage A — prepare and validate recording instrumentation
Create a new isolated experiment with references to frozen v52 assets; do not edit originals. Prefer a separate recorder that writes bounded chunks and flushes metadata. Any future instrumentation patch must be reviewable and limited to recording. First verify action/state ordering using synthetic fixtures and the saved archives, then compare recording on/off on one existing DEVELOPMENT placement per knife family. Those comparison episodes are regression/development, not new test evidence. Confirm the physics clock advances only through native steps and that rendering adds no physics step. Compare commands/events and criteria; do not promise bit-identical contacts before measuring.

### Stage B — six-episode collection pilot
Use one new prospective development placement per family/face combination (six total). Freeze proposal seed and all six candidates before execution; apply the existing reach/clearance screen without consulting native outcomes. Keep exclusions with reasons. Run one environment at a time. Stop after these six attempts and inspect every episode, whether passing or failing. Do not silently replace failures until a clean success-only set appears.

Pilot acceptance: complete provenance, valid and synchronized frames, correct 13-joint mapping, 0.05 s command cadence, exact command-chain consistency, unchanged action limits, all required phases and terminal checks, no attachment/extra knife pose writes, and practical disk/RAM/runtime. No safety-stop failure permits expansion. Non-safety failures remain evidence and trigger review rather than automatic tuning.

### Stage C — provisional first learning dataset
Only after the pilot passes and resource estimates fit:
- 60 training placements: 10 per family/face stratum;
- 12 validation placements: 2 per stratum;
- reserve 24 fresh final test placements: 4 per stratum, with no training or tuning access to their images/outcomes.
These are proposed first-pilot counts, not a statistically powered paper design or a guarantee of learning. Six pilot episodes are development-only and are not included in the 60/12/24 counts. Record all attempts; train only from complete expert successes, report attempted/eligible counts per stratum, and review shortfalls before collecting replacements.

Freeze whole-episode splits prospectively. Exclude prior development and qualification placements (including v53 and this session's repeat); compare position and yaw proximity using an explicit documented threshold chosen before sampling. Use the existing prospective screening procedure and retain exclusions. Preserve old v32 splits if those data are used for any diagnostic/pretraining experiment. Do not mix older and newer experts without a separate comparison. Versioned copies and near-duplicate placements must stay in the same split. Final test evaluation begins only after model/preprocessing choices are frozen; any test-driven change retires those tests to regression status.

## 5. Resources and collection stop rules
Read-only snapshot: ~29 GiB free disk, ~24 GiB available RAM, ~31 GiB total RAM. GPU access is already established in this chat. No new throughput, training-memory or simulator-performance benchmark was run.

Storage is the immediate scale constraint. A native-resolution 72-episode training/validation set at 30 s each would be ~86.5 GiB raw for RGB/depth alone. Compression may reduce this, but older low-resolution archives are not a reliable prediction. Do not start bulk collection on the current disk budget.

Proposed pilot safeguards: one simulator, no concurrent trainer; separate per-episode output; maintain at least 10 GiB free disk and 8 GiB available host RAM, check before and during collection, and reserve finalization space. These are new resource-management proposals, not physics or success-limit changes. Compute permitted next-episode size from measured pilot peaks and stop if there is insufficient headroom. Preserve partial output on interruption. Do not delete historical files automatically.

Measure pilot wall time by phase, renderer time, peak host/GPU memory, disk growth and archive compression. Then choose additional storage or a separately reviewed bounded lossless/chunked recording design. A smaller training image representation can be derived offline with explicit provenance; it must not silently change the camera used by the expert. No defensible full collection/training duration can be promised until these measurements exist.

## 6. Gates before any training
1. Freeze and hash full expert dependencies; confirm originals remain unchanged.
2. Resolve recording format, timestamp alignment and camera preprocessing.
3. Pass the six-stratum collection pilot and resource review.
4. Produce a validated dataset manifest with honest failures, eligibility and split counts.
5. Prepare a separate student runtime with matching action/observation semantics and independent unchanged safety/success checks.
6. Replace the fixed-time contact label; define recurrent sequence batching and normalization fitted on training data only.
7. Present the bounded imitation training configuration, checkpoint rules and closed-loop evaluation plan for authorization. No RL reward or training is included in this collection plan.

## 7. Deliverables and limitations
`data_inventory.json` is the detailed archive inventory. Both audit scripts are supplied. `source_integrity.json` records the checked frozen contract and inspected code hashes. Audit findings are based on static code, saved metadata/commands and sampled images, not new native execution. Historical results were read rather than reproduced. Exact render freshness and no recording-induced dynamics change remain pilot questions.

Recommended next authorized task: implement isolated recording/validation tooling and finalize the pilot manifest, then review it before any demonstration collection. Training remains a later, separate step.
