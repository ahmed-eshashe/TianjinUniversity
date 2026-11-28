# Native starting-grip connection — 22 November 2026

The connection was constructed and tested in Isaac Sim, but is **not fully validated**. The second trial completed the commanded connecting motion and a supported endpoint hold; its knife orientation missed the required endpoint tolerance. No palm seating or lift was attempted.

## Measured state and offline connection
Reconstructed the earlier actual four-finger starting grip from native joint/body/knife telemetry using the actor's XYZW quaternion convention. FK agrees with the measured palm position to 0.352 micrometres and orientation to 0.338 microradians; the recorded relative-tool transform also agrees. The measured knife orientation differs from the hypothetical repaired-path start by 0.057424 rad (3.29 degrees).

Actual contact has tiny simulator overlaps (maximum cooked overlap about 2.73 micrometres), so the measured state was kept separately from a planning projection. The projection grounds the knife by only 0.132 micrometres and refits contacts to the unchanged 50-micrometre targets; maximum finger adjustment is 0.002440 rad. It is not a claim that the real contacts already equal these idealized surfaces.

The projection and 24 subsequent connecting poses passed the existing geometry, IK, joint, strict static support and positive board-support checks; minimum environment clearance is 3.572 mm. Native trials independently rebuilt and checked this path from their newly acquired live state before moving.

## Trial 1 — saved as native_bridge_01
Original approach/closure/balance and isolated ring recruitment acquired the three-second four-finger starting hold. The bridge used position targets with the acquired command preload retained. It stopped at 0.8 seconds after ring support fell below 0.3 N for longer than the unchanged 0.2-second allowance. Other fingers and the board retained support. No seating, load transfer or lift followed. This trial remains unchanged.

## Trial 2 — saved as native_bridge_02
The isolated bridge was revised to retain the original thumb/index/middle pressure control and existing ring-force feedback. Motion pauses below the existing ring control band, preserving the prior ring target floor, increments and unloading rule. Start/midpoint/end ring preload-clearance sweeps passed before motion. No gains, friction, actuator efforts or safety limits changed.

The trial reached the end of its commanded connection and held for three seconds. It took 17.5 simulation seconds including feedback pauses. Across the motion, 14 control windows had insufficient four-finger support, with maximum consecutive duration 0.1 seconds (below the unchanged stop allowance); minimum ring load was 0.179 N. Thus continuous above-threshold support throughout the motion was NOT achieved. During the final three-second hold, minimum thumb/index/middle/ring loads were 2.652 / 1.422 / 1.214 / 0.333 N. Board support stayed above 1.043 N throughout and above 1.107 N during that final hold.

Endpoint measurements:
- Knife position error: 1.089 mm, within the predeclared 2 mm acceptance bound.
- Knife orientation error: 0.038230 rad (2.190 degrees), exceeding the predeclared 0.02 rad (1.146 degrees) bound.
- Hand position error: 0.137 mm; hand orientation error: 0.000242 rad; maximum hand-joint error: 0.007352 rad. These passed their predeclared bounds.
- Knife orientation residual in target-local rotation-vector coordinates: [-2.147, 0.426, 0.085] degrees, predominantly roll.
- Actual final palm–handle gap: 36.965 mm. Palm contact was not the objective of these connection trials and was not established.

The endpoint hold passed; knife orientation alone caused the endpoint acceptance failure. Do not change this result to a pass or relax the tolerance after the fact. The offline static feasibility did not establish dynamic object-pose tracking under compliant contact.

## Preservation
756 entries across prior preservation manifests matched. Original actor functions and original pre-lift sequence prefix remain unchanged. Both runs' runtime knife material and solver audit files match the previous native run. Launch arguments differ only in output directory. Isolated bridge hooks are separate engineering controllers; baseline files were not edited. No training or demonstration collection occurred. All trials stopped before palm seating, retention latching, load transfer or lift. The original full-pickup success flag remains false and therefore the actor exits 1; custom connection result files describe the actual validation outcome.

## Resume
Use native_bridge_02 as evidence that support feedback can carry the small wrist motion, not as a qualified path start. The next engineering change needs object-pose feedback to correct the remaining knife roll while preserving finger and board support. Check its commanded geometry and force envelope before any additional native trial. Also reduce brief ring-support dips. Revalidate the endpoint against the same tolerances before attempting any of the repaired palm-seating path. Training remains blocked.

Key evidence: measured_start.json, planning_projection.json, bridge_plan.json, native_bridge_01/native_bridge_result.json, native_bridge_02/native_bridge_result.json, native_bridge_02/bridge_endpoint_errors.json, residual_audit.json, VALIDATION_native_bridge_01.json and VALIDATION_native_bridge_02.json. native_support_validation.png plots actual control-window loads.
