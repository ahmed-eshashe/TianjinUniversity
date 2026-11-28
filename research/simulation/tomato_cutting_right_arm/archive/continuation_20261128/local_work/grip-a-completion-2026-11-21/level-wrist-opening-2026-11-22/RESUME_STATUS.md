# Resume state — completed 23 November 2026

Read REPORT.md. Two level-wrist experiments finished; neither qualified.

native_level_01: constant planned wrist height, adjustable orientation. All 208 opening windows supported; board minimum 0.995 N. Stopped at 2.060 mm knife-position error after 37.49% of path. Actual ring/little opening 0.937/3.253 degrees.

native_fixed_02: constant planned wrist height and orientation. Board minimum 0.995 N; one 50 ms ring-support dip (0.290 N), then recovery. Stopped at 2.059 mm knife-position error after 24.26% of path. Actual ring/little opening 1.031/2.071 degrees.

No endpoint holds, no palm contact, no improvement in palm gap, no lift, training or demonstrations. Both native processes exited. Keep the previous open-ring-little/native_open_02 small-opening result as the last completed posture diagnostic, not a promoted baseline. All 1,747 prior manifest entries matched; physics and safety stops unchanged.

Next blocker is knife displacement during opening despite board support. Need a validated correction based on measured knife drift and/or contact-force allocation, not a relaxed position threshold. Save all next work separately. Current tools are run_level.py and run_fixed_rotation.py plus their matching hooks/planners. Current results are failure evidence, not training-ready demonstrations.
