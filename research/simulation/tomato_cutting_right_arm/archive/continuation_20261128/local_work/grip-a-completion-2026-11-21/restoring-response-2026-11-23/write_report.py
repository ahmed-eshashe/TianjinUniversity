from pathlib import Path
import json
P=Path(__file__).resolve().parent
r=json.loads((P/'opening_comparison.json').read_text());assert len(r)==2
cols=[r['native_restoring_03'],r['native_restoring_repeat_04']]
rows=[('Opening qualified',*[str(x['posture_qualified']) for x in cols]),('Path advancement',*[f"{100*x['path_fraction']:.2f}%" for x in cols]),('Supported windows',*[f"{x['supported_windows']}/{x['samples']}" for x in cols]),('Maximum knife displacement',*[f"{x['max_position_mm']:.3f} mm" for x in cols]),('Actual ring opening',*[f"{x['ring_opened_deg']:.3f} degrees" for x in cols]),('Actual little opening',*[f"{x['little_opened_deg']:.3f} degrees" for x in cols]),('Minimum ring load',*[f"{x['min_ring_N']:.3f} N" for x in cols]),('Minimum board reaction',*[f"{x['min_board_N']:.3f} N" for x in cols]),('Final palm gap',*[f"{1000*x['final_palm_gap_m']:.3f} mm" for x in cols]),('Palm load',*[f"{x['palm_contact_load_N']:.3f} N" for x in cols]),('Online targets passed',*[f"{x['passed_online_checks']}/{x['online_checks']}" for x in cols])]
table='| Measurement | First combined run | Fresh-acquisition repeat |\n| --- | --- | --- |\n'+'\n'.join('| '+' | '.join(row)+' |' for row in rows)
text='''# Restoring-response diagnostics and opening consistency test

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

'''+table+'''

Both opening tests ended at the bounded duration with incomplete paths. Qualification requires the complete path, at least 1 degree actual ring opening, at least 5 degrees actual little opening, and a three-second supported endpoint hold. Neither test satisfies those requirements. Palm contact remains absent. The correction reached its cap; the advance gate stopped further opening when drift crossed 1 mm.

The preceding contact-only test reached 20.67% and 2.034 degrees little opening. The new combined protocol reached more partial opening, but includes a preceding response pulse and a changed starting contact state, so this is descriptive progress rather than a clean single-variable causal comparison. The repeat uses the same saved setup; it is not randomized robustness validation across knife sizes or placements.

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
'''
(P/'REPORT.md').write_text(text)
(P/'RESUME_STATUS.md').write_text('''# Resume status

All four native runs and final validation completed. Read REPORT.md, opening_comparison.json and probe_analysis.json. A +X restoring direction was repeated near the starting grip; the combined opening retained support but paused before qualifying. No palm contact and no complete larger opening. Baseline, physics and original safety limits unchanged; no training or demonstration collection.

Do not overwrite existing outputs or rerun into their folders. Preserve final_artifact_hashes.json. Further work requires a new isolated experiment addressing restoration through the changing contact state; do not relax guards or silently enlarge the tested correction cap. No native process should remain running.
''')
(P/'LEARNING_GATE.md').write_text('''# Learning gate: closed

No training or demonstration collection. Local restoring response and partial opening are engineering diagnostics. Neither combined run qualified for the full opening or palm contact. Require full-path support, actual opening criteria, endpoint hold, and repeatability before subsequent palm seating/lift qualification and any training-data decision.
''')
print('Final reports written')
