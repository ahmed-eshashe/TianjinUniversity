# Palm-first contact work — 21 November 2026

## Result and limits

A **local, initialized near-grip closure** now establishes palm contact and passes a 12-second native hold with the original physics and safety limits. This is a useful terminal-stage result, **not a completed pickup-to-wrap transition or a cutting-load qualification**.

The successful test starts with the hand already around the handle and a planned palm gap of 2.241 mm. Applying fixed joint targets lets the handle settle onto the palm. No finger-transfer stage is executed. The connection from the earlier pickup/cage to this starting pose remains unvalidated. The ring finger is not carrying sustained load.

In test 44, palm load first exceeded 0.3 N at 0.15 s; thumb plus three fingers first met the support criterion at 0.20 s. Therefore this does **not** demonstrate an uninterrupted three-finger-supported approach into palm contact. The existing startup grace and all subsequent support-loss stops were retained without changes.

## Validated local endpoint

Tests `near_supported_hold_43` and `near_supported_hold_44` use the same initialization and fixed joint targets. Test 43 passes after the settled three-second natural hold; test 44 repeats those commands through 12 seconds.

Test 44 final 0.05-second mean loads:

| Contact | Force |
|---|---:|
| Palm | 0.651 N |
| Thumb | 3.742 N |
| Index | 0.728 N |
| Middle | 0.840 N |
| Ring | 0 N |
| Pinky | 0.892 N |

Peak fixed-window contact load: **12.888 N**, below the unchanged 50 N stop. Maximum relative drift during the final hold: **0.00252 mm**; maximum rotation during that hold: **0.00167 degrees**. These final-hold metrics exclude startup settling. Startup-relative maximum displacement and rotation are recorded separately in `VALIDATION.json`; do not compare them as the same measurement.

The original supported-wrap contract is retained: palm and thumb each above 0.3 N; at least three fingers above 0.3 N; a loaded finger opposing thumb or palm; three continuous seconds of support; unchanged retention, force, joint, environment and unsupported-clearance checks. No proxy cutting loads were applied in these new tests.

![Actual native initialized hold](/home/omen/Documents/ChatGPT/shahod work/grip-a-completion-2026-11-21/palm-first-transfer-2026-11-21/near_supported_hold_44/final_review.png)

## Why the previous approach failed

The original revised-thumb cage was only validated for a short hold. The matched stationary test 38 lost all finger contacts and exceeded the existing angular-speed limit at **8.77656 s**, without any seating motion. Its peak guarded load remained 9.05 N. This separates starting-grip fragility from the motion-planner problem.

The initial 2 mm pivot tests also failed before meaningful palm progress:

| Test | Outcome |
|---|---|
| 36, pivot prefix | Angular-speed stop at 4.50260 s. |
| 37, preserve initial arm target preload | Removed the starting arm-target jump, but still stopped at 4.69896 s. |
| 38, matched fixed-target hold | Angular-speed stop at 8.77656 s; starting cage insufficiently stable for a longer transfer. |
| 39, transverse wrist orientation | Completed 12 s with thumb plus index/ring/pinky support and no safety stop. The predeclared four-finger control check remains failed because the middle finger stayed below 0.3 N. |

Test 39 changed both the starting wrist/object orientation and the corresponding force-model targets, so it does not isolate orientation as the sole cause of improvement. World gravity and physics were unchanged.

Offline pivot, locally rolling, and gradual contact-slide paths were also screened. Some approach the palm geometrically, but none qualified as a complete supported route. They contain force-feasibility failures, local contact-anchor errors, or proximal-finger collision conflicts. A finite 161-orientation screen did not find one fixed wrist orientation supporting the entire accepted geometric pivot prefix. This is a finite search result, not a proof that all possible routes are impossible. These rejected routes were not executed beyond the short separately screened prefix.

## Near-grip correction

The later near-grip candidates use the earlier `route_clear_candidate` topology, where thumb and fingers can oppose each other before palm support. This differs from the previous turn's `cooked_candidate` topology, which relied on the palm for opposition.

The fixture was initialized 80 mm higher than the old endpoint to pass conservative full-robot/environment clearance screening. This is an initialization change only; no simulated lift or object teleport after initialization is claimed.

Tests 40–42 brought the handle into palm contact but failed the unchanged three-finger support check because the pinky was too lightly loaded. Trial 41 followed the initial geometry model's predicted preload direction and reduced the native pinky force. Its failure is preserved. The recorded native distal contact had a different normal after settling. A material-point Jacobian evaluated at that actual contact showed approximately **−0.027 m/rad** normal motion, identifying positive joint motion as the inward preload direction for the settled contact.

Trial 42 used that direction but reached only 0.228 N at the stop. Trial 43 increased the pinky target to initial q + 0.020 rad, still below the existing 1.6 rad target bound and within the unchanged 0.020 rad per-control-step cap. This passed. Trial 44 repeats and extends it. No gains, damping, effort limits, friction, collision geometry, contact offsets or safety thresholds were changed.

## Preservation and reproducibility

- All **217 frozen baseline files** were verified unchanged.
- All **65 hashed artifacts from the preceding thumb-contact review** were verified unchanged.
- All native executed sources retain the original simulation/actuator construction and original observation/safety function; only isolated initialization and diagnostic command loops differ.
- Historical recording preservation is checked separately in `recording_preservation.json`.
- No training or demonstration collection occurred. Diagnostic logs and final review images are not learning demonstrations.
- All failed trials and offline rejected candidates remain saved.

Latest successful specification: `near_supported_hold_44.json`.
Runner: `native_near_supported_long_hold.py`.
Before any rerun, copy the spec to a new filename and assign a unique output tag; existing output directories are deliberately protected against overwrite.

The user-approved additional pip download-cache cleanup removed 3.086 GiB of cached downloads only. The manifest is `approved_cache_cleanup_20261121.json`. Installed packages, project files and recordings were not removed.

## Remaining work

1. Connect the accepted pickup/cage to the near-palm starting pose with a qualified supported approach. The currently screened pivot/slide routes are rejected; do not execute them as if validated.
2. Retain the existing palm/three-finger hold gate before any later finger redistribution. No redistribution has been demonstrated in these tests, and the ring remains unloaded.
3. Qualify the complete sequence and cutting-like load retention before approving demonstrations or training. A successful initialized endpoint must not be labeled as a successful pickup demonstration.
