# Latest grip investigation — 25 November 2026

Full firm grip is NOT achieved. No training or demonstration collection. Baseline, physics and safety limits are unchanged.

## Proven progress
`native_recruitment_11` starts from the original scene: ring/little remain open during reach, wrist clearance adjustment precedes closure, and the unloaded thumb is prepositioned to yaw1.08 before contact. All five fingers then maintain opposed support for3s with sub-micrometre knife drift. Native acquisition and preservation checks passed; output is frozen. Palm support remains0N; no lift qualification.

## Seating diagnostics
- `checkpoint_wrist_10`: relocated thumb avoids the earlier large spike during this test, but board support reaches4.0288N and stops. Actual palm gap increases.
- `checkpoint_wrist_11`: prevent downward servo from cancelling pressure relief, within original correction limits. Stalls, then established finger support is lost.
- `checkpoint_wrist_12`: add board-pressure feedback to thumb target within original target bounds/slew. Stalls until original45s segment timeout.
- `checkpoint_wrist_13`: rotate correction about hand origin rather than knife origin, same correction bounds. Running; path advanced farther but measured palm gap initially increased. No palm or lift qualification.

All checkpoint runs are reconstructed diagnostics, not original-start pickup-to-lift proofs. The unchanged native support, force, board-clearance, knife-tracking and deadline guards govern each test.
