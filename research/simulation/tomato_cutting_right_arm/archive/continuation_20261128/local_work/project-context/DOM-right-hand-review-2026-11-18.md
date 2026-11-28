# DOM right-hand project review — 18 November 2026

## Ownership and authority
The current user owns the right-hand work: knife pickup, secure grasp, and tomato cutting. Her fiancé owns the left-hand tomato-holding work. They share this account. Do not infer ownership from account identity or mix the two workstreams.
This review is familiarization, not authorization for training, physics changes, hardware operation, or publication.

## Sources and locations
- Publishing checkout: `/home/omen/teamwork_projects/tianjin-tomato-sync`; clean at review, branch `codex/tomato-preparation-20261031`, local tip `f7f68f74` (Expand project history with detailed tomato mechanics explanations).
- Archived project: `research/simulation/tomato_cutting_right_arm/` in that checkout. GitHub branch contents were accessible through the connector; remote tip equality was not independently established.
- Original working project: `/home/omen/teamwork_projects/tomato_cutting_right_arm`.
- Newer experiments: `/home/omen/Documents/Codex/experiments`.
- Continuation record: `/home/omen/Documents/Codex/2026-11-17/new-chat/DOM-Right-Hand-Continuation-2026-11-17.md`.
- Reconstructed conversation: `/home/omen/Documents/Codex/tomato_chat_archive_20261116/` (not a verbatim transcript).
- Historical narrative and mechanics explanations: `/home/omen/Documents/Codex/project-history-20261114/history.txt` and `mechanics.txt`, with the illustrated PDF and build sources alongside.

## Reconstructed progression
1. Early robot setup established joint interfaces, bounded IK, camera access, passive hand followers, resource checks, and scripted grasp baselines. The right-side interface comprises seven independent arm joints and six independent hand joints, with passive followers. Early tiny PPO updates were a software/resource benchmark, not learned pickup.
2. Earlier arranged-scene grasps and wrapped grips were limited baselines. Board-supported handle tilting was not equivalent to unsupported pickup. Some geometry/static wrench checks passed without a dynamic grasp passing.
3. The strict tomato branch explored spring/volume mechanics, cohesive patch damage, finite-triangle and swept contact, irreversible work, withdrawal/reclosure, native reaction transfer, and transactional rollback. The historical 9.638916015625 mm insertion checkpoint was partial: it did not establish separation.
4. DiSECt-derived and CRESSim investigations exposed coverage, contact, convergence, and persistent-fragment independence problems. The v01–v27 custom sequence produced component repairs, including consistent mechanics, cut-aware integration, local crack freedom, and geometry/GPU optimizations; it did not complete the requested fast, qualified tomato system.
5. v28 explicitly changed scope to an approximate particle/bond model. The restricted eight-body task benchmark reported 136.8 aggregate transitions/s, excluding articulated robot dynamics, rendering, and policy inference. It was not policy training or a full-robot rate. Material response, directional fracture, particle gaps, proxy blade, and timestep sensitivity remain disclosed approximations.
6. v29 improved rendering; v30 compared scripted motions. v31 coupled approximate tomato mechanics to measured robot blade motion and returned reaction, with a one-millisecond delay. It completed a restricted cut/withdraw/settle demonstration using an ideal fixed knife mount and fixed bottom tomato support. This does not demonstrate the fiancé's hand holding the tomato or a free grasp surviving cutting loads.
7. v32 introduced restricted visual contact-only pickup (7/8 fresh short-knife tests). v33 expanded perception across three shapes and two faces. v34's compliant-contact pilot passed material fixtures but failed retention and was not adopted.
8. v35–v51 developed contact order, retained closing targets, reachable tripod geometry, supporting fingers, visual profile selection, path preflight and thumb clearance. Broad evaluations continued to fail and remain failures.
9. v52 corrected short-knife approach: open index preshape (0.72 rad cap), four-second guarded descent, stop on intended contact, measured-pose holding and remainder preflight. v53 then passed a narrower frozen qualification.

## Current authoritative pickup reference
Controller: `/home/omen/Documents/Codex/experiments/vision_knife_pickup_guarded_approach_20261115_v52/actor_guarded_approach_v02.py`.
Evaluation: `/home/omen/Documents/Codex/experiments/vision_knife_pickup_guarded_qualification_20261115_v53/`.
The actor uses learned head RGB-D target prediction and grasp-style selection followed by engineered arm/finger control. It is not a successful learned joint-motion policy. Its code rejects policy and teacher overrides in this evaluation entry point.
The sequence checks reach and path, approaches, settles preshape, descends, establishes opposing contact, balances grip, transfers load, lifts, and holds. Knife pose is written once at reset, with no attachment or subsequent commanded knife motion.
Saved execution uses CPU physics at 1920 Hz and a configured 20 Hz control interface. Do not confuse GPU availability with physics being GPU-run, or assume every arm target is sampled at the same rate without inspecting tick().

## Independently checked in this review
- All 18 file hashes in EVALUATION_CONTRACT.json match current files.
- All twelve per-case result.json files report success and approximately 3.0005208 seconds hold.
- Three trained knife models, two flat resting faces, two placements per combination.
- 87 prospective proposals screened; 75 excluded. The 12/12 result is conditional on the reachable/clearance-screened subset, not random whole-board or unseen-object success.
- Final report records 76.7–120.0 mm handle rise, maximum fixed-window contact-load metric 43.06485 N, and no recorded safety violations. This is not an experimentally calibrated instantaneous peak force.
- Historical correction: v44 reports 2/4 attempted successes, whereas v51 reports 4/6. A reconstructed chat summary misattributes the latter count to v44. Prefer the experiment records.
- All twelve v53 configuration files have record_demo=false; no demonstration*.npz archives exist in v53. Diagnostic trajectories and selected images alone are not a verified training-ready observation/action dataset.

## Viewing session
Separate launcher: `/home/omen/Documents/Codex/experiments/knife_pickup_viewing_20261118/view_pickup.py`.
The GUI rerun of `guarded_test_short_face0_01` saved success=true in `view_20261118_001048/result.json`.
Viewing changes enable Kit GUI, refresh rendering, choose the review camera and hold the final display without further physics steps. The wrapper executes a modified source string while retaining the original __file__ for asset resolution. Its view_actor.py and view_manifest.json identify the actual viewing modifications; the actor's own source.py/hash fields refer to the original source and must not be mistaken for full wrapper provenance.
The new viewing run is a repeat of an existing test, not another independent qualification case. The failed initial headless viewing attempt is separately retained.

## Continuation choices
The historical learning direction was imitation learning followed by bounded residual RL. Neither successful motion learning nor integrated free pickup-and-cut is established.
Before implementation, select whether to prioritize learned pickup motion, broader grasp coverage, or retention/cutting integration. For learned pickup, first audit available datasets and define actual policy inputs, action timing, sequence boundaries and held-out cases. Preserve v52/v53 as the frozen reference and collect any new demonstrations in a separate experiment. Do not reuse qualification cases as fresh independent tests after tuning on them.
For cutting integration, first establish grasp retention under relevant tool loads and reconcile knife geometry/support assumptions with v31. Real material calibration, active dual-arm coordination and hardware transfer remain separate work.

## Review coverage and limits
Reviewed the continuation record, repository rules and metadata, archive overview, reconstructed history, substantial historical narrative/mechanics text, experiment outcome records, latest actor/sequence/configuration/criteria, and individual v53 results. Some bulk outputs were truncated; not every historical source line, binary asset, raw trajectory, recording, or report has been exhaustively inspected. This is a working project map, not a complete forensic audit. No training, controller edit, physics edit, commit or publication was performed for this review.
