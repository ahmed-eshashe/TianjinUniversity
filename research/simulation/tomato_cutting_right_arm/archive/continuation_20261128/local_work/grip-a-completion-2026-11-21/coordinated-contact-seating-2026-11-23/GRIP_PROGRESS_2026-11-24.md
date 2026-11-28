# Firm-grip development status — 24 November 2026

A firm palm-supported grip has **not** been achieved. The work remains isolated controller development in Isaac Sim, without training or demonstration collection. Original baseline files, physics and safety limits remain preserved.

| Trial | Recorded supported windows | Actual inward movement | Final palm–handle gap | Peak ring force | Peak board load | Outcome |
|---|---:|---:|---:|---:|---:|---|
| 21: motion-only wrist pause above 1.2 N |790/790|−0.193mm|36.487mm|1.507N|3.227N|Supported stall at ring command ceiling |
| 22: retain more thumb/index support |770/770|+0.256mm|36.037mm|1.908N|1.573N|More movement, then supported stall at ring command ceiling |

Trial 22 retained thumb/index minimum force targets at 80% of the preceding stable hold; middle remained 60%. These are controller targets, not safety caps. Trial 21 and 22 started from identical measured knife/hand poses and joint commands. This comparison is still one trial per setting, not a robustness qualification. Both preserved the original 4 N ring safety cap,0.65 N board progression/hold gate, command bounds and other original guards. Neither passed the first inward checkpoint, established palm contact, or attempted a lift.

Each result was checked against the prior preservation manifests, original actor functions and runtime material/solver audit. The only launch-argument difference was the separate output directory. Results are frozen in native_motion_force_window_entry_21_hashes.json and native_opposition_entry_22_hashes.json.

## Current diagnostic

Trial 23 is active in native_wrist_release_probe_23. It uses the trial 22 controller configuration to establish a fresh grip, then tests a 10-micrometre wrist release and return at a supported stall. Finger commands stay fixed during the probe, apart from a bounded initial ring-closing preload of at most 0.0002 rad to retain command-ceiling headroom. The diagnostic retains the original force, clearance, support, tracking, velocity and cumulative wrist-motion bounds. Its outcome is not yet known.

The trial 23 starting knife pose differs from 22 by 0.130 mm and 0.005474 rad. Its before/move/return measurements must therefore be evaluated within that run; it is not an exact replay of 22.

The motivation is a force-realization mismatch: at the trial 21 stall, the allocation model assumed upward hand support, while measured board load is consistent with the hand pressing downward. Logged normal/friction forces agree with the vertical accounting within 0.001 N. Full horizontal force balance was not verified, so this is not a complete wrench reconstruction. Changing the modeled normal-force targets alone does not prove that the required tangential support is produced.

A useful diagnostic response will still need an integrated, supported seating trial. The unchanged acceptance criteria remain in FIRM_GRIP_ACCEPTANCE.md: actual palm contact, continued finger support, validated controller handover, and the original load-transfer/lift/hold checks. No current result meets those criteria.

Measured-progress plot: [Trial 21 and 22 comparison](/home/omen/Documents/ChatGPT/shahod work/grip-a-completion-2026-11-21/coordinated-contact-seating-2026-11-23/actual_seating_progress_21_22.png). This is a telemetry plot, not a simulator screenshot.

Resume update: Trial 23 was no longer running when checked. Its log ended at 26.8 seconds with 536/536 supported entry windows, before the wrist diagnostic. Those partial records passed preservation and physics checks and were frozen. Trial 24 is now replaying the same diagnostic in a new folder. Its first 198 entry records match trial 22 exactly. No wrist-response result or firm grip has yet been established.

## Matched wrist diagnostic result
Trial25 completed the no-wrist-pulse comparison against24. All756entry records and60pre-pulse diagnostic records match exactly. Both diagnostics retained support in260/260windows; original baseline, runtime physics and recorded guards passed validation.25files frozen (113files).

| Mean ring force | Pulse24 | Fixed wrist25 |
|---|---:|---:|
| Baseline |1.795N|1.795N|
| Matched outward hold |1.054N|1.609N|
| Matched return hold |0.972N|1.418N|

This one matched pair supports an additional unloading effect from the10µm pulse:0.555N during the hold and0.446N afterreturn. It does not establish a calibrated gain or repeatability. Both hands physically settled despite fixed commands, and both finalknife orientations exceed the unchanged0.005rad progression gate (24:0.005512;25:0.007096). Both have0N palmcontact and about36mm palm gap. No grip/lift qualification.

Trial26 was intentionally stopped duringstartup after review found a50ms offset when reconstructing the original segment deadline from the firstmotionrow. Originaltransition occurs in the precedingpressure row. No recovery stage was executed. All65files preserved and interrupted-run baseline/physics validation passed.

Trial27 now repeats24 and adds a6s bounded orientation-recovery diagnostic:3s held-command internalcorrection alignment,3s quarter-gain orientation correction. Originalreference and exactdeadline retained, fixedfingers, originalforce/support/command/velocitycaps, and actualwristtranslation/rotationratechecks. Offline target/clearance andfloat32commandratepreflights pass. No native recovery result yet.

## Native27 completed
630entry+260release+60recoveryhold windows allsupported (950/950). Originalbaseline, runtimephysics, recordedguards, knife reference andexactsegmentdeadline validated. Recovery stopped before rotation at the unchanged1.2N high-ringmotiongate. No palmcontact, inwardcheckpoint or grip qualified.

This starting grip differed from24. Its10µm pulse reduced meanringload from1.268N to1.199N; returning restored1.268N. Orientationalreadywithin0.005rad gate. The effect depends strongly on contactstate; no generalgain calibrated. Blindreturn canundo unloading. Candidateheldrelease endpoints0–40µm passofflinegeometry, but no nativeforce-response or supportclaim exists for them. No simulation remains running. Nextwork: contact-guidedboundedrelease andhandover, retainingalllimits. See RESUME_AFTER_NATIVE27.md.
