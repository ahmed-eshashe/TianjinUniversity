# Thumb contact transition review — 21 November 2026

Firm palm seating and a full pickup-to-wrap sequence remain unvalidated. No demonstrations were collected and no training was started. All new scripts, candidates and native outputs are isolated in this directory. The original controller, scene assets, physics, actuator limits and safety guards were preserved.

## Native results

| Test | Outcome | Peak guarded contact load | Interpretation |
|---|---|---:|---|
| 29: align thumb contact normal | Stopped at 6.15 s: insufficient opposing finger support | 6.41 N | Avoided the earlier 5.76 s spike on this prefix, but lost support. |
| 30: alignment plus early finger recovery | Reached 12 s; final natural hold failed | 16.42 N | Palm gap remained 29.55 mm; not a seating success. |
| 31: extend the same recovery approach | Contact stop at 13.56875 s | 184.98 N | Alignment/recovery delayed the force event rather than resolving it. |
| 32: move initial thumb contact onto a distal feature | Startup retention stop | 6.52 N | Positive 0.2 mm initial thumb gap allowed startup slip. |
| 32b: same feature with 0.005 mm positive initial gap | Passed 3 continuous seconds of thumb-plus-four-finger support | 9.05 N | Static initialized cage only; palm unloaded. Rotation 1.36°, maximum slip 0.721 mm. |
| 33: original motion planner from 32b | Angular-speed stop at 8.9375 s | 9.60 N | No large spike in tested prefix, but handle not seated; palm gap about 31.95 mm before stop. |
| 34: add modest thumb preload feedback and earlier finger recovery | Angular-speed stop at 6.975 s | 17.50 N | Contact transition unloaded the fingers; firm seating failed. |

Changing the initial thumb pose moved its contact onto a different portion of the cooked collision surface. This is an experimental pose change, not a collision-geometry change. Both the initial contact and preload differ from the older 450.22 N run, so this is not a controlled claim that one geometric feature alone caused or fixed the problem.

In test 34 the contacts changed within a few physics steps: thumb/middle correction forces rose, other contacts disappeared, and the knife subsequently exceeded the existing 1 rad/s angular-speed envelope. The saved history and raw contact details preserve this evidence. The precise solver-level cause is not established.

## Near-palm construction checked offline

As an alternative to the long transfer, generated configurations 0.5, 1 and 2 mm away from the previously validated `cooked_candidate` palm-supported endpoint. Joint poses were solved to keep five distal contacts at positive 5 micrometre gaps. Actual palm gaps were approximately 0.600, 1.100 and 2.100 mm. These are initialization geometry changes only.

All three passed the local hand/knife gap checks but failed the quasistatic gravity wrench test without palm support. A 26-direction gravity screen for the nearest candidate also found no feasible solution under the screened contact/actuator bounds. This finite screen is not a proof of global infeasibility.

The contact normals show why this is a poor bridge: the thumb and fingers are on similar sides of the handle in this particular endpoint, and the palm supplies the opposing contact. Their pairwise thumb/finger normal dot products are positive, so this no-palm pose also fails the existing opposition requirement. No native run was launched for these rejected candidates. Their full robot/environment clearance was not qualified.

## Next engineering step

Construct a staged contact-transfer path that brings the palm into contact while the existing thumb/finger opposing support is still maintained. Then redistribute finger contacts into the cutting grip. The near-palm endpoint above cannot simply be opened and used as a supported intermediate pose. Screen each intermediate for actual cooked-shape clearance, contact opposition, gravity support and reachable arm posture before any native execution; retain all existing force, velocity, retention and support stops. Do not respond to these failures by increasing gains, friction or limits.

The revised thumb cage in 32b is a useful initialized starting point, not a learned policy or a demonstration of pickup. The older validated palm-supported endpoints remain terminal references only. Neither is evidence of a continuous successful pickup-to-wrap route.

## Preservation and scope

`VALIDATION.json` verifies all 217 frozen baseline files and confirms the original observation/safety guard function is retained verbatim in all seven native executions. The final preservation check verified 2,068 historical files, 3,125 pilot frames and 23 pilot artifacts, with no changes. Its result is copied to `recording_preservation.json` here.

Experiments use privileged simulated state and engineered position-target loops. No knife attachments, runtime knife teleporting, physics modifications, safety-limit increases, demonstrations or training were introduced. Knife pose is assigned only at experiment initialization. All failed runs are retained.

Disk space is low (about 1.7 GiB at the last check). No further cache cleanup was performed during this work; the earlier user-authorized cleanup remains recorded in the parent directory.
