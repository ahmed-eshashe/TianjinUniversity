# Original wrist-correction bounds retained

The original `../grip-a-completion-2026-11-21/coordinated-contact-seating-2026-11-23/board_gap_target.py` computes a bounded rotation about the knife origin first (lines 6–10), then adds an independently bounded translation (lines 10–14). `orientation_target.py` sets rotation to at most 1 degree with 0.5 degree/s slew. `wrist_tracking_target.py` sets additive translation to at most 0.5 mm with 0.1 mm/s slew.

The new isolated v3–v5 diagnostic hooks initially imposed an additional conservative constraint: counting displacement caused by rotation against the additive translation budget. In wrist03, that extra coupling saturated at 0.5 mm and blocked both rotation recovery and pressure relief, even though original rotation allowance was not exhausted.

`bounded_wrist_pressure_v2.py` restores the original independent meanings. It logs rotation-induced displacement, additive translation, and total hand-position correction separately. Additive translation is upward-only to relieve board pressure toward 2.5 N. It remains within 0.5 mm and 0.1 mm/s. Rotation remains within 1 degree and 0.5 degree/s. All commanded joint slew, joint bounds, loaded collision clearance, measured support, board force, knife tracking, velocity, and deadline guards remain unchanged. Measured knife pose is never grounded or reset. The original fixed knife reference remains fixed.

This does not establish native grip success. Offline geometry and correction-limit audits must pass before a new native test; the test must then pass the unchanged native guards and qualification criteria.

# Index/middle unloading

The original `adaptive_board_entry_hook.py` line 56 permits positive index/middle preload from 0 to 0.1 rad. An added experimental clamp around the acquired preload had prevented sufficient unloading in wrist02. Hook v5 and later restore the original zero lower bound for these two digits only. Their conservative closing ceilings remain unchanged, as do absolute acquisition joint caps and all native support/force guards. The baseline files are untouched.

# Shared pressure and wrist-tracking allowance

`bounded_wrist_tracking.py` retains the same independent rotation bounds and the same additive translation sphere (0.5 mm) and slew (0.1 mm/s). Horizontal wrist tracking and upward pressure relief share this one translation allowance; there is no second translation budget. The vertical component remains nonnegative.

The geometric wrist goal is the rotated path pose plus the pressure-relief height. Horizontal tracking feedforward adjusts the actuator command to reach that goal. The controller logs both poses and both errors. The unchanged 0.2 mm advancement condition compares measured wrist position against the geometric goal. The actuator-command error is logged separately. Neither knife reference nor knife error is reset or redefined. Loaded collision checks use the actual joint command and actual knife pose.

The later `bounded_wrist_tracking_v2.py` extends servo tracking to all three axes. Pressure relief and servo feedforward still share one total translation budget. The total, the servo component, and the pressure-relief component are each bounded to 0.5 mm and 0.1 mm/s. A common bounded update prevents component cancellation from bypassing the total-command limit. The geometric goal and actual gap checks remain explicit. Synthetic servo-sign checks only verify the direction and bounds of feedback; they do not establish performance in Isaac Sim.
