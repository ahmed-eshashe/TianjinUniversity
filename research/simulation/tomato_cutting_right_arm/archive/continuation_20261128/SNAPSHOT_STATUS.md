# Current disposition — 28 November 2026

The latest experiment actually ended on25 November; older notes still describe it as pending. No simulation is currently running. This update records saved outcomes only and performs no new simulation, training or demonstration collection.

## Verified intermediate milestones

- `native_subset_acquisition_01`: original-start open-ring/little approach followed by four-contact thumb/index/middle/little acquisition. Three-second supported hold; max acquisition knife drift about2.821µm. Palm and ring remain unacquired.
- `checkpoint_sticking_roll_04` and `_05`: reconstructed balanced force handover passed; final means thumb3.452N, index1.127N, middle1.319N, little1.741N; max handover drift0.0534mm. This is not an original-start pickup proof.
- `checkpoint_sticking_roll_08`: one-degree authored-axis roll and three-second supported hold passed its recorded scope, with eight saved audits. Final actual axis projection1.169313degrees, max position error0.403032mm. Final position error about0.394mm exceeds the0.25mm next-motion gate. No palm contact, ring acquisition or lift.
- `checkpoint_sticking_roll_09`: stricter0.25mm handover condition did not pass. PI braking retained support but settled above the gate; operator stopped it, audits preserved.

## Most recent native run — newly reconciled, not re-run

`full-firm-grip-2026-11-24/checkpoint_subset_flat_02` used `run_subset_flat_entry_v5.py`, `subset_force_handover_v5.py`, `subset_flat_entry_hook_v5.py`, and `yaw_balanced_retention_v1.py`.

Its saved results report reconstructed hold PASS and flat-specific force handover PASS, followed by inward entry FAIL (`Flat inward entry not qualified`). The entry reached its45.0 simulated-second deadline with900 samples, commanded fraction0.315, measured palm progress **−0.519095mm** against required+0.368938mm, final knife-position error0.714373mm and rotation error0.00601022rad. Final palm and ring loads were0N. Overall `result.json` reports success=false. These are raw saved outcomes; the previously used independent post-run audit suite has not been completed for this final run. Do not rerun the simulation to establish that it failed.

The predecessor `checkpoint_subset_flat_01` also failed: max drift0.805125mm, palm progress−0.588097mm, stopped after growing drift and negative palm approach. Its eight saved audits preserve the distinction between guard/provenance passes and a failed task.

## Other work preserved

The18 November six-episode pilot passed archive/camera/configuration checks:3125 RGB-D/action frames across short/medium/wide knives and two faces. It remains development data for the older pickup controller, not demonstrations of the requested natural palm grip. Historical student checkpoints remain unqualified. No new training should be inferred from their presence.

The continuous roll→inward offline candidate was rejected by its directed-force screen. `run_subset_after_roll_flat_v1.py` is explicitly disabled because its separate-controller transition lacks correction-budget continuity validation. The two-contact-order sparse screen did not establish a continuous force-feasible route. Static candidates, synthetic junction states, replay windows and planned poses are not native success evidence.

## Publication scope

Baseline v52, v53 evaluation, native results, physics and hard limits remain unchanged. This is an archival and planning milestone, not a publication-grade robustness claim. No independent seeds or new native checks are being invented or launched to satisfy a research checklist.
