# Candidate A: isolated grip engineering

This is experimental teacher/control development, not learned behavior. No demonstrations have been collected and no training has run. Original controller, scenes, physics settings, actuator limits, and existing recordings are preserved.

## What is demonstrated

The original cooked-shape candidate holds the knife unsupported for three seconds but fails the 1 N blade-up probe. A revised palm-supported wrap passes the completed load tests below. These are initialized-grip tests: they do not establish that the robot can acquire this grip from a knife on the board.

| Test | Pass | Sim seconds | Max slip (mm) | Max rotation (deg) | Peak guarded load (N) |
|---|---|---:|---:|---:|---:|
| anchored_feedback_transfer_16 | False | 5.951 | — | — | 7.864 |
| axial_gravity_cage_hold_27 | False | 8.000 | 0.316 | 0.216 | 4.989 |
| axial_gravity_cage_hold_27b | True | 3.100 | 0.261 | 0.188 | 4.929 |
| cage_balanced_closure_21 | False | 7.584 | — | — | 13.124 |
| cage_power_closure_18 | False | 0.081 | — | — | 4.666 |
| cage_power_closure_19 | False | 7.357 | — | — | 13.344 |
| cage_yaw_closure_20 | False | 8.550 | — | — | 13.837 |
| contact_directed_seating_22b | False | 25.000 | — | — | 8.934 |
| cooked_wrench_hold_01 | True | 3.100 | 0.359 | 1.305 | 12.716 |
| cutting_reaction_1N_02 | False | 4.279 | 6.829 | 15.148 | 17.993 |
| full_pose_axial_seating_28 | False | 5.760 | — | — | 450.225 |
| full_pose_axial_seating_28_repeat | False | 5.760 | — | — | 450.225 |
| gravity_assisted_cage_hold_25 | True | 3.150 | 3.697 | 12.646 | 25.737 |
| gravity_assisted_seating_26 | False | 7.100 | — | — | 25.737 |
| gravity_retained_preload_14 | False | 5.959 | 10.005 | 10.533 | 4.896 |
| gravity_wrist_clear_transfer_13 | False | 6.051 | 7.702 | 15.005 | 5.370 |
| object_relative_transfer_15 | False | 0.550 | — | — | 4.429 |
| palm_advance_seating_23 | False | 23.500 | — | — | 8.934 |
| route_clear_hold_05 | False | 8.000 | 0.525 | 3.092 | 21.844 |
| route_initial_audit_04 | False | 0.001 | 0.000 | 0.000 | 71.336 |
| route_supported_down_07 | True | 8.500 | 0.550 | 3.092 | 21.844 |
| route_supported_load_06 | True | 8.500 | 0.506 | 3.092 | 21.844 |
| route_supported_side_minus_09 | True | 8.500 | 0.506 | 3.092 | 21.844 |
| route_supported_side_plus_08 | True | 8.500 | 0.506 | 3.092 | 21.844 |
| route_wrap_hold_03 | False | 0.001 | 0.000 | 0.000 | 71.336 |
| side_cage_hold_17 | True | 3.300 | 2.383 | 2.721 | 8.934 |
| surface_retained_preload_11 | False | 3.833 | 10.125 | 4.896 | 13.117 |
| surface_slow_prefix_12 | False | 6.372 | 6.980 | 5.271 | 268.710 |
| surface_transfer_10 | False | 3.582 | 10.015 | 3.713 | 6.044 |
| thumb_yielding_seating_24 | False | 7.450 | — | — | 8.934 |

## Test definitions and limits

A dash means that metric is not reported under that name. The machine-readable results retain acquisition, tracking, and final-hold measurements separately; these use different reference frames and must not be compared as one slip metric.

Blade probes act at knife-local [-0.26, 0, 0] m: ±1 N in local Y and ±0.5 N in local Z. Each ramps up during 3.5–4 s, holds full force during 4–5 s, ramps down during 5–5.5 s, and checks recovery through at least 8.5 s. These proxy loads are not a tomato-cutting qualification.

The supported-wrap v2 contract was declared before its new runs: palm and thumb each >0.3 N, at least three fingers each >0.3 N, and a loaded finger opposing the thumb or palm (normal dot product <−0.5), averaged over 0.05 s. Support must persist during the full load and through a continuous final three-second hold. The earlier palm-only opposition test remains failed and is not relabeled. A palm-supported human-style wrap can use thumb/finger opposition while the palm cradles the handle; the revised test represents that topology.

Unchanged safety checks include the original 50 N fixed-window contact guard, blade/unknown-knife-contact stop, joint state/3 rad/s speed checks, and environment contact guards. Endpoint retention limits remain 10 mm slip, 15 degrees rotation, minimum unsupported clearance 3 mm, and board support <0.05 N. No knife attachment or object pose writes occur after the episode reset.

## Route status

Native transfer attempts 10–16 failed retention, contact-load, or reach checks. The offline route has not produced a passing native pickup-to-wrap transfer. Test 17 separately validates an initialized thumb-plus-four-finger cage; its palm remains clear of the handle, so it is not the requested terminal grip. Tests 18 onward investigate gentle closure from that cage, not pickup from the board. Test 18 stopped during startup before closure. Subsequent startup-phase contracts are declared in their separate specs; earlier failures remain unchanged.

The revised initialized wrap principally loads index, middle, and pinky; the ring finger is not yet carrying sustained load. No claim of a four-finger loaded grasp is made.

## Preservation

The latest hash check verified 217 frozen baseline files; changed files: 0.

Known unresolved kitchen sublayer and rendering warnings are unchanged. New experiment files are contained in this directory.

![Actual native simulated wrap](route_supported_load_06/final_review.png)
