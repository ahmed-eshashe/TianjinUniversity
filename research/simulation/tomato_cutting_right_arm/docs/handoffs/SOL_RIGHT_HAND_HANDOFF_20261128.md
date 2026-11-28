# Sol execution handoff — right-hand knife grip — 28 November 2026

## Mission and current authorization

Achieve an eventual natural, firm knife **handle** grip: approach with ring/little fingers open, close after reaching the handle, seat the handle in the palm, and retain support through lifting. The left hand/tomato work belongs to the user's partner and is outside scope.

**Current authorization is archival/planning and read-only analysis only: ZERO simulations, ZERO training, ZERO demonstration collection.** The user's latest instruction overrides earlier open-ended requests to continue until success. Future native tests require a new explicit instruction. This document is a conditional execution plan, not permission to launch its later stages.

Preserve the baseline, physics, safety limits and existing evidence. Changes, if subsequently authorized, belong in a new isolated directory. Never edit historical trials, overwrite recordings, weaken stops, attach/teleport the knife, or reset a retention reference to conceal drift. No real-robot action.

**A full firm grip has NOT been achieved.** The latest native trial ended on 25 November; a 28 November process check found no experiment running. Historical PID/session/CURRENT_STATUS files are stale. Do not resume them automatically.

Progress archive was pushed first in commit `6bbb0a54fb740032139881395ad60a7350953ae1` on `codex/tomato-preparation-20261031` in `ahmed-eshashe/TianjinUniversity`. Its hashes were checked before publication. No native simulation or training was performed for this handoff.

## Paths and evidence map

These aliases are documentation shorthand, not shell variables:

| Alias | Absolute path |
|---|---|
| REPO | `/home/omen/teamwork_projects/tianjin-tomato-sync` |
| PROJECT | `/home/omen/teamwork_projects/tianjin-tomato-sync/research/simulation/tomato_cutting_right_arm` |
| ARCHIVE | `/home/omen/teamwork_projects/tianjin-tomato-sync/research/simulation/tomato_cutting_right_arm/archive/continuation_20261128` |
| WORK | `/home/omen/Documents/ChatGPT/shahod work` |
| F | `/home/omen/Documents/ChatGPT/shahod work/full-firm-grip-2026-11-24` |
| BASELINE | `/home/omen/Documents/Codex/experiments/vision_knife_pickup_guarded_approach_20261115_v52` |
| EVAL | `/home/omen/Documents/Codex/experiments/vision_knife_pickup_guarded_qualification_20261115_v53` |

Original controller: BASELINE/`actor_guarded_approach_v02.py`; frozen configuration includes `scene_config.json`, `pickup_criteria.json` and its dependency lineage. Original continuation notes: `/home/omen/Documents/Codex/2026-11-17/new-chat/DOM-Right-Hand-Continuation-2026-11-17.md`.

ARCHIVE/`MANIFEST.json` maps original absolute paths to archived copies, already-published identical copies, or local-only files. ARCHIVE/`RESULTS_INDEX.json` indexes 713 result summaries; it is mechanically extracted evidence, not independent validation. ARCHIVE/`ARCHIVE_VERIFICATION.json` records 22,886 included/already-published file hash checks without mismatches.

20,422 files were newly included; 2,464 were already archived identically; 10,848 remain local-only. Large assets, arrays, recordings and oversized traces are indexed by location/size, not uploaded. Text over 32 KiB may be losslessly gzip encoded. Read with `gzip.open(path, 'rt')`. Source scripts retain laptop paths and are not a portable installation. Do not execute a launcher, including `--help`, merely to inspect it: some have top-level execution.

## Read order: avoid rereading the whole project

First pass: maximum 12 targeted source/result reads (choose from the ordered list below; it is not a requirement to read every listed file), maximum 20 minutes of active analysis, one agent, no web research or subagents. Count this handoff as one read. Stop and report what remains if the cap is reached.

1. This document and `SOL_TEST_BUDGET_20261128.json`.
2. ARCHIVE/`SNAPSHOT_STATUS.md` for reconciled disposition.
3. F/`checkpoint_subset_flat_02/subset_entry_result.json` and `roll_load_result.json` (extract summary fields, do not dump all samples).
4. F/`subset_flat_entry_hook_v5.py` and `yaw_balanced_retention_v1.py`.
5. F/`checkpoint_subset_flat_01/subset_entry_result.json` for matched comparison.
6. F/`subset_force_handover_v5.py` and `plan_subset_flat_entry_v2.py` as needed for reference/goal interpretation.
7. WORK/`grip-a-completion-2026-11-21/coordinated-contact-seating-2026-11-23/FIRM_GRIP_ACCEPTANCE.md`.
8. At most one additional validator or tracking module selected by the evidence.

Do not start with the long F/`RESUME.md`, stale `CURRENT_STATUS.json`, every historical controller, or every archive entry. Expand reading only with an explicit reason and a later budget. Read repository AGENTS instructions before any eventual edits; its research repeatability requirements do not authorize simulations now.

## What the results actually establish

All entries below are saved engineering diagnostics, not publication-grade robustness or generalization evidence. An overall actor `success=false` can coexist with a narrowly scoped intermediate pass.

| Trial under F | Established result | Unmet requirement / implication |
|---|---|---|
| `native_subset_acquisition_01` | Original-start approach with ring/little open; thumb/index/middle/little acquisition and 3 s supported hold. Max recruitment drift about 2.8213 µm. | Palm and ring unacquired. This is the reusable open-approach milestone, not a firm grip. |
| `checkpoint_sticking_roll_04`, `_05` | Reconstructed balanced stationary handover; final thumb/index/middle/little approximately 3.452/1.127/1.319/1.741 N; max handover drift 0.0534 mm. | Cold solver/zero joint velocity reconstruction; no original-start complete proof, palm or lift. |
| `checkpoint_sticking_roll_08` | One-degree authored-axis roll plus 3 s supported hold; eight saved audits. Actual projection 1.169313°, max position error 0.403032 mm. | Final error about 0.394 mm exceeds the 0.25 mm next-motion gate. No palm/ring/lift. Do not rerun this passed scope merely to confirm it. |
| `checkpoint_sticking_roll_09` | Bounded PI brake preserved support and constraints. | Stricter handover failed: max error 0.360374 mm, final about 0.3324 mm, correction saturated. Stopped at 20.9 simulated seconds. |
| `checkpoint_subset_flat_01` | Flat-specific force handover passed; eight saved audits distinguish preserved guards from task failure. | Inward entry failed. Initial palm gap 43.1813 mm; actual palm progress −0.588097 mm; max drift 0.805125 mm; stopped at 12.6 s amid growing drift. |
| `checkpoint_subset_flat_02` — LATEST | Reconstructed hold passed; flat-specific handover passed in 3.8 s. | Inward entry failed at 45 s / 900 samples. Commanded fraction 0.315, actual palm progress **−0.519095 mm**, required **+0.368938 mm**. Final position error **0.714373 mm**, rotation error **0.00601022 rad**, palm/ring **0 N**, supported palm hold **0 s**. Overall success=false. |

Latest flat_02 final thumb/index/middle/little loads: 2.286757/1.170911/1.074668/0.876510 N. Its handover loads were 1.782890/0.968036/1.006200/0.616790 N. These raw saved results were reconciled during archiving; the independent final post-run audit suite was **not completed**. Complete a bounded read-only audit before making any stronger claim. Do not rerun the simulation to discover that it failed.

Flat_01 and flat_02 have different durations/stopping conditions. Smaller final negative progress in flat_02 does not by itself prove improvement. Compare at matched commanded fraction and elapsed stage time; report both final and maximum errors.

## Relevant implementation files (all under F unless stated)

| Role | Files | Status / caution |
|---|---|---|
| Open approach/acquisition | `run_subset_acquisition_v2.py`, `pinky_closure_hook_v1.py`, `subset_recruitment_hook_v2.py`, `plan_pinky_placement_v1.py`, `plan_subset_recruitment_v2.py` | Preserve proven scoped behavior; no automatic repeat. |
| Best supported roll | `run_sticking_roll_v8.py`, `sticking_roll_hook_v8.py`, `little_roll_brake_v1.py` | Roll-only pass; insufficient handover margin. |
| Latest inward attempt | `run_subset_flat_entry_v5.py`, `subset_flat_entry_hook_v5.py`, `subset_force_handover_v5.py`, `plan_subset_flat_entry_v2.py`, `plan_subset_flat_geometry_v2.py` | Failed task. Launcher is for provenance, not a recommendation to run. |
| Latest retention change | `yaw_balanced_retention_v1.py`, `yaw_balanced_retention_v1_audit.json`, `thumb_retention_goal_v1.py` | Thumb extra cap 0.5 N; little compensation cap 0.25 N; common goal ramp 0.025 N/window. 81 offline bound checks are not native success. Planned normal torque cancellation does not prove cancellation of measured frictional wrench. |
| Coupled tracking | `bounded_knife_motor_tracking_v11.py`, `bounded_knife_tracking_reserved_v11.py` | Fixed authored grasp point; preserve shared correction budgets and continuous state across handovers. |
| Force/contact analysis | `force_priority_v1.py`, `project_subset_contacts_v1.py`, `contact_force_increment_v1.py`, `motion_force_check_v2.py`, `motion_wrench_v1.py` | Force priority prevents reference correction from closing an already overloaded finger while unloading. Offline friction feasibility is a hypothesis, not native proof. |
| Read-only validators to inspect before using | `validate_subset_motion_v2.py`, `validate_subset_feedback_v1.py`, `validate_subset_force_priority_v1.py`, `validate_subset_projection_v1.py`, `validate_subset_palm_progress_v3.py`, `validate_checkpoint_run.py`, `validate_subset_reconstructed_hold_v1.py`, `validate_subset_roll_load_v1.py` | Use only selected relevant checks. Confirm imports/CLI/output locations first; write new audit output separately. Palm progress validator uses geometry/USD reads; never initialize SimulationApp. |

Known environment: `/home/omen/miniconda3/envs/isaaclab_6/bin/python`; use `PYTHONDONTWRITEBYTECODE=1` and `OPENBLAS_NUM_THREADS=1` for lightweight offline analysis. Do not install dependencies or change environment settings automatically.

### Rejected paths: do not repeat blind

- Roll_01 and _02 lost index support; _03 and _04 stalled despite stronger support.
- Motor tracking v10 in roll_05 exceeded the 1 rad/s angular speed guard (1.071405 rad/s). Do not adopt it.
- Roll_06 and _07 overshot/stalled; more force or gain sweeps are not a justified next step.
- Roll_09's stricter gate failed despite PI braking; do not weaken the gate to call it a pass.
- Offline coarse motion search found no full route; local alternative-direction search reached only beta 0.0375. Sparse thumb/index and earlier three-contact screens did not establish a continuous feasible route.
- `run_subset_after_roll_flat_v1.py` is explicitly DISABLED because correction-budget continuity across its controller transition is unvalidated. Do not remove its stop.
- `plan_roll_then_inward_v1.py` / `roll_then_inward_hook_v1.py` were prepared only; directed-force screening rejected the flat-after-roll route. Two-degree axis planning is also offline only.
- Synthetic poses, reconstructed checkpoint states and recorded-motion replay windows are not original-start native validation.

## First Sol assignment — analysis only, tightly bounded

Create a fresh `WORK/sol-readonly-audit-<timestamp>/` for derived reports; leave inputs untouched. No copying huge recordings. Record input hashes and exact selected files.

Within the 20-minute / 12-read budget, run at most **four lightweight analysis commands**, at most **five minutes each**, total active analysis still capped at 20 minutes. Batch summary extraction where useful. Never import an executable launcher. If an existing validator writes into its input directory, adapt an isolated analysis copy or use a read-only extraction instead.

1. Reconcile flat_02 terminal result and guard disposition using existing data. Distinguish qualified handover from failed entry, terminal timeout from a hard guard, and commanded fraction from actual motion.
2. Compare flat_01 and flat_02 over their common progress/time range. Extract actual palm-to-handle change, knife translation/rotation, measured contact loads versus force goals, wrist correction and pressure contributions, and remaining correction budgets. Check whether the apparent inward motion was cancelled or reversed by retention/pressure feedback, a frame/sign issue, or genuinely incompatible contact geometry. These are hypotheses, not established diagnoses.
3. Check the latest yaw compensation's bounds and realized effects from saved telemetry. A nominal torque calculation is insufficient. If necessary data are absent, explicitly say so; do not generate another trial to fill the gap.
4. Check frozen-file hashes and recorded safety outcomes once. Reuse existing passed audits when inputs match. Select only the validators needed for a disputed conclusion; do not automatically rerun the full suite.

Deliver one report of **at most 500 words plus a compact metrics table**: evidence, uncertainty, most likely failure mechanism (or “undetermined”), exactly one proposed next change, predeclared success/failure criteria, and the remaining validation gap. Stop. No automatic implementation/native run follows this report.

If the first budget cannot establish a cause, hand back a precise missing-data question. Do not expand into controller archaeology or parameter search. Measurement/analysis defects should be fixed in isolated analysis, not compensated by changing the robot controller.

## Conditional development roadmap — requires renewed authorization

Do not promise that the existing hand can achieve the reference grip under the frozen constraints. If geometry/force feasibility cannot be established, report that limitation rather than relaxing constraints.

### Gate 1: one evidence-driven candidate

After the read-only report and explicit authorization, choose **one** hypothesis and **one** isolated candidate. If feedback composition/continuity is wrong, fix that narrow defect. If the force-feasible closing path is geometrically incompatible with the board/palm, author one alternative wrist/closing path while preserving the open approach. Do not change both gains and trajectory without a reason that can be independently evaluated.

Offline screen: at most two targeted checks, at most six representative poses total (entry, transitions, worst clearance, endpoint). Check loaded geometry, force feasibility, continuous command/feedback state and fixed references. Static passes are prerequisites only. An offline failure ends this candidate; no grid search or automatic replacement candidate.

### Gate 2: actual inward progress without loss of support

One short native candidate may be authorized after Gate 1. Predeclare the measured palm-gap reduction, reference frame, observation interval and uncertainty before running. Positive commanded progress is insufficient. Preserve acquired thumb/index/middle/little support and all existing gates. Retain ring/little open until arrival, then close around the handle with board clearance.

A useful partial result must reduce **actual** palm-to-handle gap while satisfying support, drift and safety criteria. A paused controller above its next-motion gate is not a completed transition. Do not reset correction budgets/references or loosen the 0.25 mm advance gate to continue.

### Gate 3: qualified palm and ring support

Establish native palm load ≥0.3 N with thumb/index/middle/ring each >0.3 N, opposed thumb/index normals, acquired little support retained, and a continuous 3 s supported stationary hold. Confirm actual loaded geometry and board/blade/self clearance. Palm and ring are currently missing. No lifting before this gate passes.

### Gate 4: continuous on-board handover

Transfer controller targets, preload/feedback states and total correction budgets continuously; no jump to an earlier fingertip pose. Use the final measured seated hand pose as the subsequent movement origin. Qualify handover on the board, including the existing next-motion gate and support checks. A separately reconstructed checkpoint does not prove this connection.

### Gate 5: transfer and lift, separately authorized

Follow `FIRM_GRIP_ACCEPTANCE.md` exactly: latch a fixed retention reference once before movement; 12 mm commanded transfer, actual handle rise ≥6 mm and board support below 75% of its initial value; configured 80 mm lift over 5 s; at least 3 s stable hold within the 6 s window. Continue palm/finger support monitoring. Any limit breach is a failure, not a tuning opportunity within the same batch.

### Gate 6: original-start proof and later robustness

After scoped gates pass, explicitly authorize a complete original-start open approach → acquisition → palm seating → handover → transfer/lift test. No state injection or reconstruction may substitute for this proof. One successful run is an engineering result only. Repeatability, knife placements and cutting loads require a separately budgeted plan; do not launch five seeds just because research guidance mentions them.

### Gate 7: learning readiness, later

Only after a demonstrated suitable grip, prepare a new demonstration plan and explicit approval request. Revalidate recorder/camera behavior only where changes warrant it. Separate development/evaluation placements and label failed/partial episodes honestly. Training requires a subsequent explicit user instruction and its own compute budget. None of these stages are authorized now.

## Hard test budget for any FUTURE approved batch

These are maximums, not current permission or an automatic entitlement. A narrower user instruction wins.

- One agent; one hypothesis; one candidate; no parallel simulations; no automatic sweeps.
- At most two offline checks / six poses total before native execution.
- At most **one new native candidate run**. A second run is allowed only as a confirmation of a fully passing predeclared scope, only if the user's approval includes it. **Two native runs total is the absolute batch ceiling.** A failed first run ends the batch; no retry with revised settings.
- Preserve each existing segment's ≤45 simulated-second deadline. Add a 25-minute wall-clock watchdog per native run; stop cleanly through the existing operator-stop path and allow up to five minutes for archive finalization. Do not kill a recording mid-finalization merely to meet the watchdog. Report a stuck finalizer without relaunching.
- Predeclare a 10 simulated-second no-progress stop for the tested motion stage, measured against the intended progress variable and its noise tolerance; mandatory stationary holds are exempt. This is an earlier diagnostic stop, never a relaxation of an existing guard.
- Existing safety stop occurs immediately/as configured; no continuation after loss of support, collision, speed or drift breach. Nonpositive palm progress at the defined evaluation window fails the inward-motion scope.
- Poll at most every 30–60 seconds; communicate only changes, completion or blockers. Do not reread huge logs each poll or generate long speculative analyses while waiting.
- Preflight: at least 2 GB disk free and predicted output ≤512 MiB/run. If existing capture cannot fit, stop and request a revised output budget; do not silently remove required evidence or delete caches. No unapproved deletion of old results.
- Each run gets a unique output directory and one post-run audit pass. No rerun solely for nicer pictures; use recorded frames. Do not repeat hash/audit work unless inputs changed or a specific discrepancy remains.
- Update the budget ledger before/after each authorized test. Exhaustion, failure or uncertainty ends the batch and produces a short decision report. No autonomous budget renewal.

## Frozen limits and acceptance sources

The frozen source/configuration is authoritative; verify exact scope and units before future execution. If this summary conflicts with source, stop and report the conflict; never silently select a looser value.

| Constraint | Preserved value / meaning |
|---|---|
| Native/control rate | 1920 Hz physics / 20 Hz control |
| Part mean force caps | Palm 4 N, thumb 8 N, other fingers 4 N; original actor contact guard 50 N remains |
| Board support band | 0.65–4 N; pressure target/advance operating bands are not replacements for hard limits |
| Acquired finger support loss | ≤0.3 N for >0.2 s triggers existing stop |
| Knife drift guards | 2 mm / 0.02 rad for >0.2 s; preserve the stricter 1 mm diagnostic envelope and 0.25 mm advance gate where applicable |
| Knife speeds | Linear ≤0.2 m/s, angular ≤1 rad/s |
| Joints / command increments | 3 rad/s joint velocity; arm step 0.04, hand step 0.02; true joint limits plus arm q5 absolute ≤0.9 and q1 ≤1.9 |
| Clearance | Preserve loaded board >3 mm, blade >2 mm checks and actual board >0 / blade >2 mm; no self/non-hand intersections |
| Before lift | Existing minimum tool-height constraint ≤0.003 m |
| Thumb / preload | Thumb pitch ≤0.315; ring positive preload ≤0.028; preserve existing effort/stiffness envelopes |
| IK tolerance | 0.0003 m / 0.003 rad |
| v11 shared translation budget | Total 0.5 mm / 0.1 mm/s, split base 0.4 mm / 0.08 mm/s plus motor 0.1 mm / 0.02 mm/s |
| v11 rotation budget | 1° / 0.5° per second |
| Retention additions | Original thumb extra cap **0.5 N** (some older prose incorrectly says 0.4); latest little compensation ≤0.25 N |

Acquisition and nominal seating joint caps differ: inspect the relevant source and `SEATING_SCOPE.md`; do not transplant caps across scopes. Existing materials audit reported static friction 0.8 / dynamic 0.6; offline cone μ=0.4 is a planning assumption, not a physics change or a measured native friction model. No material/solver/collision/mass/time-step changes are allowed.

## Existing data and historical context

Under WORK:

- `learning-readiness-2026-11-18/AUDIT_AND_COLLECTION_PLAN.md`: 18 historical archives, 14 saved successes / 4,741 usable samples before startup filtering. Older images 240×320; startup stale frames require care. v53's twelve successes are evaluations, not equivalent motion-learning archives. Existing student checkpoints are failure evidence, not accepted learned controllers.
- `demonstration-pilot-run-2026-11-18/PILOT_REPORT.md`: six frozen development placements (short/medium/wide × two faces), 3,125 RGB-D/action frames at 20 Hz, native 640×480, 13 joints. Archive/camera/config checks passed. These are **older pickup** demonstrations, not positives for the requested palm-supported natural grip.
- `recording-finalization-v2-2026-11-18/README.md`; `recording-native-validation-2026-11-18/VALIDATION_REPORT.md`, `BASELINE_VARIABILITY_REPORT.md`, `MEDIUM_WIDE_VALIDATION_REPORT.md`: recorder finalization and recording-on/off evidence. Preserve recordings; don't redo checks without a relevant change. Missing kitchen USD sublayer remains unresolved/unchanged; camera freshness evidence is not a complete latency proof.
- `grip-feasibility-review-2026-11-18`, `grip-a-refinement-2026-11-21`, `grip-a-contact-establishment-2026-11-21`, `grip-a-completion-2026-11-21`, `open-finger-approach-2026-11-24`, `wrist-delayed-closure-2026-11-24`: earlier geometry/contact experiments, archived for targeted consultation only.
- `knife-grip-viewing-2026-11-22` and `knife-grip-viewing-2026-11-24`: viewing/replay tools. “Recorded motion / no physics re-simulation” does not validate grip forces or live performance.

## Report and stop contract

Every future batch report should give: authorization scope and test count; one hypothesis/change; input and baseline hashes; output path; actual palm progress/contact forces/drift/clearance/hold duration; guard disposition; scoped PASS/PARTIAL/FAIL/UNVERIFIED; unresolved evidence; one next decision. Keep narrative ≤500 words. A support-only pass must never be reported as a full grip. Do not consume another batch without a fresh user decision.
