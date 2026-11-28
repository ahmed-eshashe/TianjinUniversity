# Firm-grip continuation: validated results

**A full firm grip has not yet been demonstrated.** No native palm contact or supported lift has qualified. No training or demonstration collection has started.

The original full-start pickup in `native_recruitment_10` achieved three seconds of opposed five-finger support. The newer checkpoint runs reconstruct that grip and requalify it in native physics. They are diagnostic tests, not complete pickup demonstrations.

| Diagnostic | Outcome | Furthest commanded palm-gap reduction |
|---|---|---:|
| checkpoint_wrist_01 | Motion deadline | 0.345 mm |
| checkpoint_wrist_02 | Finger-support stop | 0.280 mm |
| checkpoint_wrist_03 | Motion deadline | 0.465 mm |
| checkpoint_wrist_04 | Finger-support stop | 0.770 mm |
| checkpoint_wrist_05 | Finger-support stop | 0.775 mm |
| checkpoint_wrist_06 | Insufficient actual palm movement | 1.000 mm |
| checkpoint_wrist_07 | Contact-force stop; candidate rejected | 0.315 mm |
| checkpoint_wrist_08 | Insufficient actual palm movement | 1.000 mm |

Commanded movement is not actual movement. Wrist06 reached the 1 mm command checkpoint and held five-finger support for three seconds, but actual palm-gap reduction was only **0.397 mm**, below the required 0.5 mm. It was correctly rejected. The palm was still about 45 mm from the handle.

Wrist07 retained a lighter thumb grip while stationary, but the knife slid during motion and triggered the original contact-force stop at approximately **1,780 N**. That is a failed force test. Earlier control-window averages do not cover this terminal event; `stop_state.json` and the validation report preserve it.

The baseline actor functions and runtime physics matched the preserved baseline in completed-run audits. Correction limits, joint-command slew, and fixed knife references are checked separately from grip success. Completed output folders are preserved with SHA-256 manifests.

The required remaining evidence is native palm support, supported transfer and lift, then a complete rerun from the original open-hand approach. Offline geometry passes and reconstructed holds do not satisfy those requirements.

Active work: checkpoint_wrist_09. Counter-pitch closing wristpath + restoringthumb control + unchangedguards.
