# Adapted palm path from the corrected grip — 22 November 2026

The palm-seating path was adapted and checked offline, then tested in Isaac Sim. **Native palm seating is not validated.** Ring support is lost during the initial transition, despite successful static geometry/force checks. All prior results, baseline files, physics and physical safety limits were preserved. No training or demonstration collection occurred.

## Offline adaptation
The source is the measured final state of orientation_prebridge_01, with a 36.268 mm palm gap. A longer 17-node blend toward the old path was rejected at node 8 for about 0.172 mm of handle overlap; a bounded root refit did not produce an accepted repair. Rejected candidates are retained.

A shorter five-pose transition starts at the corrected measured grip and joins the old path at its fourth sampled index, after about 3.389 mm of planned palm-gap reduction. All five poses passed. Densification to 17 entry poses also passed. The resulting route contains 175 sampled poses: 17 new prefix samples plus 158 unchanged suffix samples from the repaired path. The final offline target remains approximately 0.050 mm palm gap. Minimum sampled environment clearance across the complete route remains 1.056 mm, inherited from the old suffix. This is finite sampled static feasibility, not continuous-motion or dynamics proof.

The measured compliant contacts and the 50-micrometre planning contact projection remain distinct. No simulated state was teleported, recentered or reset to make the projection true. The force checker retains its 0.1 mm contact eligibility, original force/torque bounds and four supporting digits.

## Native validation
### native_palm_01
Original acquisition and four-finger hold passed; orientation correction passed; the live adapted prefix and dense checks passed. Seven sampled ring preload sweeps across the route passed. The trial stopped after 0.55 simulation seconds because four-finger support was absent for more than the unchanged 0.2-second allowance. Ring load fell to 0.064 N. Virtual path progress reached 0.25 s; knife tracking and board support stayed within the trial bounds. Actual final palm gap was 36.233 mm, palm load zero. No checkpoint was qualified.

### native_palm_02
This used the revised entry tool, but orientation correction itself lost four-finger support. The palm-seating prerequisite gate blocked all entry motion. It is evidence of corrected-grip acquisition variability, not a test of the revised entry.

### native_palm_03
Unchanged repeat of the revised tool. Acquisition, orientation correction, live prefix/dense checks and sampled preload checks passed. The revised controller first required one second of supported ring settling in the existing 0.50–0.65 N band, capped planned ring-motion feedforward at 0.002 rad/s (below the existing 0.004 rad/s feedback correction rate), and commanded the pinky along the clearance-checked trajectory. Original pressure control, force-feedback increments, support threshold, stop allowance and all actor safety functions remained unchanged. The total diagnostic time budget was increased to accommodate slower motion; no force, velocity, joint or collision limit was raised.

Entry settling passed. The trial advanced farther than the first attempt but stopped at 5.65 simulation seconds after recorded ring load reached zero for five consecutive control windows. Progress reached 0.474 s of an 87 s nominal path; no checkpoint was qualified. Knife position/rotation tracking and board support remained inside their bounds. Actual final palm gap was 36.196 mm and palm load zero. Neither the shortened entry nor the full palm-seating path is native-qualified.

## What the measurements suggest
`handover_audit.json` measures an approximately 0.088 mm change in commanded hand position when the entry replaces the previous loaded arm command with a target matching the measured state. Its causal role is not proven, but preserving loaded command continuity should be audited before another seating trial.

`contact_loss_audit.json` compares intended and measured contact geometry. Near ring-force loss in native_palm_03, knife-pose error displaced the nominal ring contact point by approximately 0.087–0.124 mm. This is small relative to the 2 mm / 0.02 rad knife tracking limits, but comparable to or larger than the planned contact gaps. At the stop, the ideal-mimic reconstruction reports about 0.010 mm ring separation and no recorded ring load. These are retrospective associations; they do not isolate one cause. They show why acceptable global pose tracking and feasible static contact forces alone do not establish a maintained physical contact.

## Preservation and limits
Each completed native run verified 1,090 entries in prior manifests without mismatch. Original actor function ASTs and the original pre-lift sequence prefix match exactly. Runtime knife materials and solver audits match the prior native run. Launch arguments differ only in output directory. New controller hooks and planners are isolated here. No baseline or prior recordings were overwritten. No load transfer, lift, training or demonstration collection occurred. The original full-pickup success flag remains false and gives exit code 1; custom palm_result.json files record the relevant native test outcomes.

## Next work
Keep the adapted route as an offline candidate, not a demonstration source. Audit preservation of the loaded arm command at controller handover and evaluate contact-preserving corrections using the measured knife–hand transform during approach. Recheck board/blade clearance and force limits for those corrections. Validate only the first small inward motion and its sustained four-finger hold before attempting farther seating. Corrected-grip acquisition also needs repeatability work. Do not loosen the support-loss allowance or begin training to mask this issue.

## Key evidence
- adapted_prefix.json / adapted_prefix_v2.json: rejected longer blends.
- adapted_prefix_v3.json / dense_prefix.json / adapted_dense_route.json: accepted static adaptation.
- native_palm_01, native_palm_02, native_palm_03: complete separate native outputs.
- VALIDATION_native_palm_*.json: preservation checks and measured outcomes.
- contact_loss_audit.json / handover_audit.json: retrospective diagnostics.
- native_entry_validation.png: measured ring load and nominal path progress.
