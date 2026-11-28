# Off/off repeat and comparison with recording-on

18 November 2026, Asia/Shanghai. Requested validation completed; no pilot collection or training launched.

## Finding
The new recording-OFF repeat succeeded and exactly matches the recording-ON run in the complete saved trajectory JSON (2,503 samples). This includes the reported q, target commands, knife poses, contacts, forces, support, phase and other stored observations. No claim is made about unrecorded internal solver state between samples.

The two recording-OFF runs differ by exactly the same measured amounts as the original OFF/ON comparison. Consequently, the earlier discrepancy also occurs with recording disabled; it is not sufficient evidence that the recorder caused it. The cause of baseline variability is not identified by this experiment.

## Outcomes
| Run | Pickup / hold | Maximum fixed-window contact load | Actor wall time |
|---|---|---:|---:|
| Original OFF | Pass / 3.00052 s | 46.36605 N | 351.88 s |
| Repeat OFF | Pass / 3.00052 s | 44.30087 N | 422.50 s |
| Existing ON | Pass / 3.00052 s | 44.30087 N | 452.72 s |

Between original OFF and repeat OFF: maximum joint-position difference 0.0174965 rad; command difference 0.0219325 rad; knife positional difference 2.11993 mm; knife angular difference 0.361566 degrees. Later phase timing shifted by up to 0.0875 s. These are descriptive same-step comparisons, not new success tolerances. Early target differences begin at 0.5625 s at 2.98e-8 rad; contact differences appear later.

Repeat OFF versus ON: all those differences are zero, sample steps and phase timing match, and full saved trajectory JSON equality passes. The unchanged saved success criteria passed in all three runs; no safety limit was increased.

## Interpretation and limits
This clears the specific observed short-case discrepancy as an obstacle to proceeding with further validation: recording did not prevent an exact sampled-trajectory match with an OFF baseline. It does not prove deterministic behavior on every launch, zero sensor latency, equivalence for the other knife profiles, or statistical equivalence. There are only two OFF runs and one completed ON run for this placement. The failed initial diagnostic attempt remains retained separately.

Runtime also varies without recording: the two OFF actor times differ by about 70.6 seconds. ON was 30.2 seconds (about 7.2%) slower than the matching OFF repeat, but no precise causal recording-overhead estimate can be made from these three sequential runs. The prior 28.7% original-OFF/ON difference should be read as a pairwise timing observation, not an established instrumentation overhead.

The missing kitchen metrics-assembler sublayer remains unresolved and unmodified. The earlier camera update and archive checks remain valid in their stated scope. Medium/wide development validations have not run. The six prospective pilot placements remain untouched. All 217 frozen files still match, and configuration equality was verified after excluding only output path and record_demo.

## Evidence
- baseline_variability.json: all three comparisons and integrity checks.
- compare_variability.py: reproducible read-only analysis.
- short_repeat_off/: separate new native results, configuration and executed-source provenance.
- short_repeat_off.log: process log.

Recommended next step: the remaining matched medium/wide development validation pairs, with unchanged controller/physics and a separately scoped authorization. Do not infer permission for pilot collection or training from this completed check.
