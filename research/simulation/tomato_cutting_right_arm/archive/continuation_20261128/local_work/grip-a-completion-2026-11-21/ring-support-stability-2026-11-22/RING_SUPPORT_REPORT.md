# Ring support at the closer pickup — 22 November 2026

The isolated closer-placement pickup now passes ring-support qualification in two native Isaac Sim runs: a six-second hold (53) and a twelve-second repeat (54). The original thumb/index/middle support was retained. This validates a supported pickup prefix for the tested medium-knife pose, not a full palm-supported or cutting-ready grasp.

## Results

| Test | Ring adjustment | Outcome | Longest qualified hold |
|---|---|---|---:|
| 51, previous work | Previous 0.35–0.40 N band and contact-relative target floor −0.025 rad | Failed sustained ring-support loss | 2.1 s |
| 52 | 0.50–0.65 N band; same target floor | Failed sustained ring-support loss | 1.45 s |
| 53 | Same higher band; additional 0.003 rad opening-preload allowance | Passed | 6.0 s |
| 54 | Same control as 53, fresh pickup, longer observation and hold requirement | Passed | 12.0 s |

During run 54's final twelve seconds, the 50 ms averaged ring load ranged from **0.319 to 0.378 N**, above the unchanged **0.3 N** support threshold. Final averaged loads were thumb 2.307 N, index 1.416 N, middle 1.221 N and ring 0.377 N. Palm and pinky remained unloaded. No original-support failure occurred in the 494 continuation samples, including all full averaging windows. Early brief ring-load dips reset the qualification timer; the twelve-second success applies to the final continuous interval after settling, not to the entire recruitment period.

The maximum logged initial-lift retention displacement was 1.090 mm and rotation 3.033 degrees, within the unchanged 10 mm / 15 degree envelope. Maximum guarded continuation load was 2.993 N; the whole trial's original guarded peak was 30.846 N. Within the final twelve-second hold, sampled grip-point drift was about 0.22 micrometres and relative rotation 0.00071 degrees. These last values describe simulated state stability, not real-robot accuracy.

Final palm gap was **36.613 mm**, approximately 3.054 mm smaller than the earlier original-placement ring hold (run 48). The handle still does not touch the palm.

## Correction and unchanged limits

The old controller unloaded at approximately 0.40–0.43 N and eventually reached its experimental virtual-position endpoint. Raising the desired load band alone did not fix the problem (52). The successful correction combines the 0.50–0.65 N desired band with another **0.003 rad (0.17 degrees) of opening position preload** after contact. The experimental target floor changes from planned contact angle minus 0.025 rad to minus 0.028 rad. This calibration-range change is explicit; physical joint limits were not changed.

At fixed actual joint position, that added target offset contributes 0.009 Nm through the existing spring term. The physical finger effort cap remains 0.3 Nm. Actual steady load settled near 0.38 N, below the desired band because the position endpoint remained active; reaching the desired force band was not claimed or required for the support qualification.

The same closer wrist placement and preshape, original pickup sequence, thumb/index/middle controller, gains, damping, friction, collision geometry, solver and timesteps were retained. The original physical limits, 50 N guarded force stop, 4 N ring soft-unloading trigger, 0.3 N support threshold, >0.2 s support-loss stop, original retention envelope, velocity stops and command-step limits were unchanged. The qualification dwell was strengthened from the earlier three seconds to six and twelve seconds. Run 54's observation budget increased from 25 to 35 seconds to accommodate the longer hold; the permissible support-loss duration did not increase.

The extra virtual-target path passed an offline geometry check and a fresh live-state check before recruitment in each run. Intended handle contact was allowed, while blade clearance, cross-digit intersections, board clearance and physical joint limits were checked. Original native force and motion guards remained authoritative. No knife attachment, post-initialisation pose reset or artificial support was added.

## Evidence and scope

Run 54's recorded pickup state exactly matches runs 51 and 52. This provides a direct comparison against their failed ring continuations. Run 53 was an independent rerun with slightly different recorded pickup state. The two successful holds cover this medium-knife placement only; other knife poses, disturbances and cutting loads have not been qualified.

`closer_ring_repeat_54_validation.json` verifies 217 baseline/source/asset files, 184 previous placement artifacts, 294 earlier connection artifacts and 102 earlier palm-contact artifacts unchanged. Source reconstruction verifies that the executed baseline actor differs only by the documented placement and continuation hook insertions. All original actor functions and the original selected sequence are unchanged. Copied helpers match their launch snapshots; recorded materials and solver settings match the preceding baseline. `repeat_control_identity.json` verifies that 54 uses the same control as 53, with only the hold/observation durations and snapshot filename changed.

Use `bridge_result.json` for ring-continuation success. Each run's original `result.json` reports pickup success only and must not be used alone to qualify the continuation. Failure 52 is preserved alongside successful runs 53 and 54.

## Next step

Use run 54 as an isolated supported-pickup reference while preserving the original baseline. Re-plan further initial placement or a compatible palm approach from its actual supported state, without releasing supporting fingers. The earlier separately initialised palm target is still not a validated continuation and must not bypass or recenter the original retention guard. Palm contact, subsequent redistribution, disturbance/cutting-load checks and broader repeatability remain outstanding.

No training, demonstration collection, baseline promotion, cache deletion or external publication occurred. All new tools, diagnostics, images and results are in this directory. `ring_support_comparison.png` plots measured ring loads; `closer_ring_repeat_54/final_review.png` shows the final supported pickup, not a palm grip.
