# Rotation control and palm seating — 21 November 2026

**Rotation improved, but firm palm seating has not been achieved.** No completed pickup-to-wrap demonstration or learned policy is claimed.

At the same 7.0 s simulation time and original starting pose, contact-directed finger motion reduced rotation from 29.81° (test 21) to 9.03° (22b). Test 22b completed 25 s without a safety stop, with peak guarded load 8.93 N. Its final palm gap was still 31.87 mm. This is a stability improvement with insufficient seating progress.

A new tilted starting cage (27b) held thumb plus all four fingers for three continuous seconds, with peak rotation 0.188° and guarded load 4.93 N. Its palm was not loaded. It is an intermediate holding pose, not a completed pickup or natural grip.

## Completed seating attempts

| Test | Sim seconds | Maximum rotation from reset (°) | Peak guarded load (N) | Final sampled palm gap (mm) | Seated hold passed |
|---|---:|---:|---:|---:|---|
| cage_balanced_closure_21 | 7.584 | 34.61 | 13.12 | 15.92 | False |
| contact_directed_seating_22b | 25.000 | 20.16 | 8.93 | 31.87 | False |
| palm_advance_seating_23 | 23.500 | 21.17 | 8.93 | 31.05 | False |
| thumb_yielding_seating_24 | 7.450 | 9.97 | 8.93 | 29.14 | False |
| gravity_assisted_seating_26 | 7.100 | 13.40 | 25.74 | 30.52 | False |
| full_pose_axial_seating_28 | 5.760 | 1.53 | 450.22 | 34.13 | False |
| full_pose_axial_seating_28_repeat | 5.760 | 1.53 | 450.22 | 34.14 | False |

Different starting poses and durations must not be treated as matched comparisons. Rotations are measured from reset and include settling. Test 28’s low pre-stop rotation does not make that trajectory acceptable: its contact-load guard failed.

## Reproducible contact stop

Tests 28 and 28_repeat stopped at exactly 5.7604167 s with the same 450.2245 N fixed-window guarded contact load. Before the failing step, load was 4.228 N, knife angular speed was about 0.0325 rad/s, and no large command change was observed. A new thumb contact appeared in the failing step with reported separation −0.3003 mm and raw contact force 887.2 N. The older thumb contact remained present. The original 50 N guard stopped both tests.

The contact point moved from approximately knife-local [−154.90, −1.24, 7.00] mm to an additional point at [−157.25, −0.85, 1.63] mm. Inspection of actual recorded body poses found only sub-micrometre inscribed overlap in the cooked thumb/handle geometry immediately before the stop. Finger coupling errors were tiny. This narrows the investigation to the contact transition, but does not establish the precise collision/solver mechanism. No force limit, solver setting, collision shape, friction, mass, or physics parameter was changed to hide the spike.

Detailed evidence: [postmortem](/home/omen/Documents/ChatGPT/shahod work/grip-a-completion-2026-11-21/CONTACT_SPIKE_POSTMORTEM.json), [last 0.2 s of native states](/home/omen/Documents/ChatGPT/shahod work/grip-a-completion-2026-11-21/full_pose_axial_seating_28_repeat/pre_stop_history.json), [contact data at stop](/home/omen/Documents/ChatGPT/shahod work/grip-a-completion-2026-11-21/full_pose_axial_seating_28_repeat/stop_contact_details.json).

## Other outcomes and constraints

- Test 23 moved the palm 40 mm but carried the knife with it; it did not seat the handle.
- Tests 24 and 26 reduced thumb preload but lost the required three-finger support. They remain failed.
- Test 25 validated a palm-up cage. Test 27 did not sustain all four loaded fingers; the separate 27b test added only 0.005 rad to the experimental middle-finger position target and passed.
- The final target in the new tilted orientation passed offline geometry and gravity-only force checks, but did not pass all proxy-load directions. It is not cutting-qualified.
- Test 22 was interrupted by disk exhaustion and has no final result. It is excluded from validation. With user approval, 3.36 GiB of pip download cache was removed; installed packages and project data were untouched. Repeat 22b and later seating tests save incremental diagnostics and stop early on low disk space.

## Preservation and next engineering step

All 217 frozen baseline files match their saved hashes. Existing data checks passed for 2068 historical files, 3125 pilot frames, and 23 pilot artifacts. Every new native test retains the exact original observer and unchanged baseline physics arguments. No demonstrations were collected and no training ran.

The next motion design needs to avoid the demonstrated thumb-contact transition, rather than simply increase force or slow the same path. Candidate work: constrain the thumb to its established contact area during the initial seating motion, or explicitly plan a supported finger repositioning sequence. Check geometry, required contact support, and force feasibility before another native motion. Preserve all failed runs, retain the original force/joint/environment stops, and require a continuous three-second palm-supported hold before pickup integration or any learning data collection.

![Matched-start rotation and palm-gap comparison](/home/omen/Documents/ChatGPT/shahod work/grip-a-completion-2026-11-21/rotation_seating_comparison.png)

![Stable tilted starting cage — palm not seated](/home/omen/Documents/ChatGPT/shahod work/grip-a-completion-2026-11-21/axial_gravity_cage_hold_27b/final_review.png)
