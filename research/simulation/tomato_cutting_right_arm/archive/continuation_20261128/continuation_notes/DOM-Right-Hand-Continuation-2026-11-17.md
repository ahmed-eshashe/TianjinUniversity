# DOM right-hand continuation record

Reviewed 17 November 2026. Times below are Asia/Shanghai.

## Ownership and current purpose

The person speaking in this conversation owns the right-hand work: knife pickup, secure grasp, and tomato cutting. Their fiancé owns the left-hand work: holding the tomato still. They share this ChatGPT account. Do not assume the account owner's personal history applies to the current speaker. Keep the right-hand scope separate from left-hand development.

This review reconstructs the pause point. It does not authorize training, simulator execution, physical parameter changes, publication, or changes to either researcher's existing work.

## Authoritative locations

- Main historical workspace: `/home/omen/teamwork_projects/tomato_cutting_right_arm`
- Live experiments: `/home/omen/Documents/Codex/experiments`
- Publishing checkout: `/home/omen/teamwork_projects/tianjin-tomato-sync`
- Git remote: `https://github.com/ahmed-eshashe/TianjinUniversity`
- Branch: `codex/tomato-preparation-20261031`
- Archived project within checkout: `research/simulation/tomato_cutting_right_arm/`
- Prior conversation reconstruction: `/home/omen/Documents/Codex/tomato_chat_archive_20261116/` (all five Markdown files reviewed; not verbatim chat transcripts).
- Extended history sources: `/home/omen/Documents/Codex/project-history-20261114/`

The local checkout's latest commit is `f7f68f74`, 14 November: Expand project history with detailed tomato mechanics explanations. Its archived external experiments include v32/v33 but do not include the latest v52/v53 directories. Local November 15–16 pickup evidence is therefore newer than this checkout snapshot. No remote fetch was performed during this review, so this is not a statement about unobserved GitHub changes.

## Exact current pause point

Controller: `/home/omen/Documents/Codex/experiments/vision_knife_pickup_guarded_approach_20261115_v52/actor_guarded_approach_v02.py`

Evaluation: `/home/omen/Documents/Codex/experiments/vision_knife_pickup_guarded_qualification_20261115_v53/`

Latest final qualification report: `reports/final_qualification.json`, updated 16 November at 00:24:48. This reports 12/12 successful independent pickups for three trained knife models (short, medium, wide), two flat resting faces each, and two screened placements per combination. Every result.json was independently read during this review: all twelve report success and about 3.0005 seconds of hold. All 18 file hashes in EVALUATION_CONTRACT.json matched their current files. The report's larger historical 1778-file preservation claim was read but not independently rehashed in full.

Scope is crucial: 87 placement proposals were screened, and 75 excluded before native evaluation. These twelve tests cover a conservative reachable subset, not random whole-board success. No unseen-knife generalization claim. Earlier broader failed campaigns remain failed.

Saved outcomes: handle rise 76.7–120.0 mm; maximum reported contact-load metric 43.06 N; maximum load-transfer slip 1.573 mm; maximum rotation 3.786 degrees; no board support during successful hold; no reported safety violations in the twelve trials. The force metric is a short-window contact-load observation, not an experimentally calibrated instantaneous peak.

## What was learned, and what was programmed

Head RGB-D means color plus depth. Trained perception predicts a grasp target and selects a grasp style. Robot geometry checks whether the proposed route is reachable. An engineered controller then approaches, establishes opposing finger contacts, transfers load from the board to the hand, lifts, and holds.

The latest successful pickup uses real simulated finger contact, no fixed knife attachment, and no commanded knife pose after the episode reset. It is NOT a trained RL arm/finger motion policy. Earlier student-policy attempts and small PPO software benchmarks do not establish successful learned pickup motion.

The final short-knife correction kept the index finger more open before descent (0.72 rad cap), slowed descent to four seconds, stopped at first intended contact, held the measured arm pose, and rechecked the remaining route. Medium/wide behavior remained inherited from the preserved parent. This is a controller correction, not evidence of changing the material model to pass.

Success criteria include at least 50 mm handle rise, 3 mm whole-tool clearance, three seconds unsupported hold, opposing thumb/finger contacts, bounded 10 mm translation and 15-degree rotation drift, no blade contact and no attachments. Read pickup_criteria.json and per-run configuration before execution; do not substitute generic settings or reinterpret saved limits.

## Development history to preserve

- v32: limited initial visual pickup, 7/8 fresh short-knife tests passed.
- v33: broader image collection, visual targeting and shape/face development; not general qualification.
- v34: compliant-contact pilot passed fixture checks but failed difficult pickup retention; not adopted as the solution.
- v35–v42: grasp location, contact ordering, supporting fingers, image selection, and retention work. Development passes did not erase independent failures.
- v43: unseen narrow-handle diagnostic failed; user chose to prioritize the three trained models.
- v44/v47/v49/v51: known-model evaluations failed, including unreachable targets, wrist collisions, grip loss and finger impact. Some old STATUS/NEXT_ACTION files still say running; those are historical snapshots, not current process status.
- v52: corrected guarded approach.
- v53: final bounded qualification passed, no motion-policy training.

One archive-summary inconsistency was found: the narrative associates 4/6 with v44, whereas v44 STATUS records 2/4 attempted and v51 records 4/6. Prefer experiment-specific reports/results over retrospective prose.

## Tomato cutting is a separate completed demonstration, not integrated pickup

The early stricter material branches investigated springs/cohesive interfaces, contact, fracture-work accounting, mesh sensitivity, DiSECt-derived approaches and persistent-cut mechanics. Several component checks passed, but complete calibrated tomato cutting was not established. Preserve failures, and do not restart expired historical campaigns from their old instructions.

v28 introduced an explicitly approximate particle/bond tomato model. The restricted standalone benchmark achieved approximately 136.8 task transitions/second across eight bodies, excluding articulated robot, rendering, and learned policy inference. This is not full-robot training speed or real-tomato force accuracy.

v31 integrated that approximate model with the kitchen robot using a straight 120 mm blade, an ideal fixed knife mount and a fixed bottom tomato layer. Scripted cut/withdraw/settle demonstrations passed. The left hand did not hold the tomato. This is distinct from the later attachment-free pickup result. The complete sequence of free pickup followed by cutting under load has not been demonstrated by the reviewed evidence.

## Continuation direction

The prior handoff discusses imitation learning (learning motions from demonstrations), followed by bounded residual RL (learning small corrections to an existing controller). This is a proposed next direction, not completed training.

Before implementation, choose whether the immediate goal is to replay the qualified pickup, prepare motion-learning demonstrations, broaden pickup coverage, or integrate pickup with cutting. Preserve v52/v53 as the reference. Audit data availability before assuming stored success traces include every image/action needed for imitation. Keep new development cases separate from previously used evaluation cases.

Current review covered the complete conversation reconstruction, version status records v32–v53, final evaluation/criteria and individual outcomes, relevant controller paths, repository metadata and substantial historical material/cutting documentation. It did not inspect every line of all historical source, every large binary or every trajectory, rerun simulations, independently reproduce the results, or inspect the fiancé's left-hand implementation.
