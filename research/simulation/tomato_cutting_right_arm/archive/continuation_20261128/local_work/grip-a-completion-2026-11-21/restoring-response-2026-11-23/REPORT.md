# Restoring-response diagnostics and opening consistency test

23 November 2026. Four native simulation runs completed. All outputs are isolated here. Baseline controller, physics and original safety limits were preserved. No training, demonstration collection, intended lift, or cutting was started.

The diagnostic and consistency-test work is complete, but a natural palm-supported grip and the larger opening are not qualified. A useful local restoring direction was measured and repeated, then applied during gradual opening. The bounded correction retained support but saturated; residual drift paused opening before the target. Do not promote this controller to the baseline or describe its stationary partial posture as a successful endpoint hold.

## Protocol and controls

Stationary five-second holds preceded small pulses. Wrist pulses were +/-0.1 mm in world X and Y; ring-feedforward pulses were +/-0.001 rad. Each used a two-second ramp, hold, return, and recovery, with advancement gated by support. These are closed-loop responses with the original force feedback retained, not open-loop physical Jacobian measurements. Initial holds and inter-pulse recoveries are within-run controls, not separate matched full-duration hold experiments.

All six pulses passed offline screens and live geometry/static-force/preload screens. Geometric feasibility does not prove native support. The forward sequence stopped on ring-support loss at 26.15 simulated seconds during +Y after both X pulses. The reverse sequence completed the ring and Y pulses, then stopped on ring-support loss at 50.8 seconds after the -X return, before the final +X pulse could complete. Both stopped through existing guards; neither whole sequence qualified. Their failures and unused checked targets remain saved.

## Measured response

The first +X pulse shifted knife X by approximately -0.168 mm. Its return left a +0.199 mm X residual. An isolated fresh +X repeat shifted knife X by -0.165 mm, with continuous support, and its return again left a residual (+0.162 mm X). Thus the restoring direction was consistent locally, but the response was not reversible.

The -X pulses increased knife X by approximately +0.412 and +0.446 mm in the two sequences. The -Y pulse increased knife X about +0.197 mm. The +Y pulse gave only -0.033 mm X change while adding +0.058 mm Y displacement, and its return required support-gated pauses. Both ring-only pulses produced less than 0.001 mm displacement, comparable to small settling motion, while changing force. Initial holds drifted only about 0.001–0.002 mm.

These observations motivated positive-X-only wrist feedback instead of the preceding failed opposite-drift correction. They do not prove a universal direction for other contact states. Failures following -X and differences by order show why the isolated repeat was necessary.

## Combined opening tests

Each combined run reacquired the original grip, passed the orientation prerequisite, and executed only the isolated +X pulse. Opening was permitted only after the pulse and return completed, every response force window retained support, and mean knife X shift was below -0.02 mm. Response records are in each run's response/ subdirectory. The resulting grip was then replanned and checked before opening; no final pose was hand-placed or restored.

The correction uses gain 0.5 on positive knife X error only, capped at +0.1 mm and 0.05 mm/s, with zero correction in Y/Z. Every target is checked at 5 Hz. Existing 20 Hz finger-force feedback, ring feedforward rate, and loaded arm offset are retained. The 1 mm advancement pause and original 2 mm / 0.02 rad tracking stops remain unchanged. Force caps, support/board stops, velocity limits and physics remain unchanged. The maximum opening-phase duration is 45 simulated seconds.

| Measurement | First combined run | Fresh-acquisition repeat |
| --- | --- | --- |
| Opening qualified | False | False |
| Path advancement | 33.03% | 33.03% |
| Supported windows | 900/900 | 900/900 |
| Maximum knife displacement | 1.154 mm | 1.154 mm |
| Actual ring opening | 0.455 degrees | 0.455 degrees |
| Actual little opening | 3.258 degrees | 3.258 degrees |
| Minimum ring load | 0.458 N | 0.458 N |
| Minimum board reaction | 1.027 N | 1.027 N |
| Final palm gap | 36.467 mm | 36.467 mm |
| Palm load | 0.000 N | 0.000 N |
| Online targets passed | 225/225 | 225/225 |

Both opening tests ended at the bounded duration with incomplete paths. Qualification requires the complete path, at least 1 degree actual ring opening, at least 5 degrees actual little opening, and a three-second supported endpoint hold. Neither test satisfies those requirements. Palm contact remains absent. The correction reached its cap; the advance gate stopped further opening when drift crossed 1 mm.

The preceding contact-only test reached 20.67% and 2.034 degrees little opening. The new combined protocol reached more partial opening, but includes a preceding response pulse and a changed starting contact state, so this is descriptive progress rather than a clean single-variable causal comparison. All 900 opening sample records matched exactly, and all six compared source snapshots matched (repeat_consistency.json). The repeat uses the same saved setup; it is not randomized robustness validation across knife sizes or placements.

## Preservation and validation

All four native outputs have separate executed-source snapshots. Final validations checked 2,103 prior manifest entries with zero mismatches. Original actor functions and pre-lift sequence matched; runtime knife materials and solver audits matched; launch arguments changed only the output directory. Scene configuration was asserted unchanged. All native processes finished. Parent exit code 1 reflects that full lifted-pickup success was not attempted; read the diagnostic open_result.json files for these outcomes.

Forty offline replay samples passed for the selected positive-X correction. Each combined opening rebuilt nine live path samples and checked their preload sweeps. The plotted and JSON comparisons include actual force/pose measurements and actual finger angles; commanded targets alone are not counted as achievement.

## Remaining engineering problem

The tested correction range is insufficient to complete opening, and contact history still matters. Further work must establish a validated restoring path through the changing grip, with stable ring support, before increasing opening or attempting palm seating. Do not enlarge this experiment's cap without a separate validated test, relax drift/support stops, or treat these diagnostic traces as qualified training demonstrations. Palm seating, lift, cutting and general robustness remain unresolved.

## Evidence

- probe_analysis.json: signed pulse responses and recovery residuals, including failed sequences.
- opening_comparison.json and opening_repeat_comparison.png: combined trial/repeat metrics.
- VALIDATION_*.json: preservation and actual-opening validation.
- native_probe_forward_01/, native_probe_reverse_02/: complete diagnostic records and failures.
- native_restoring_03/, native_restoring_repeat_04/: isolated response gate plus opening, separately recorded.
- CONTRACT.json and RESTORING_CONTRACT.json: limits, gate and qualification criteria.
- final_artifact_hashes.json: final inventory, excluding itself and bytecode caches.
