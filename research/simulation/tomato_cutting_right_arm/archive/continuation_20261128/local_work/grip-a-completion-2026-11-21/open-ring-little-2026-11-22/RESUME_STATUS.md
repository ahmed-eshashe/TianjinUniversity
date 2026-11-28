# Resume state — 22 November 2026

Read REPORT.md first. Both native tests finished; no training or demonstrations.

Larger coordinated ring/little opening (68/80 nominal degrees) failed on board-support loss near 94% of path; ring support also fell. Preserve native_open_01 as failure evidence.

Smaller coordinated opening (69/85 nominal degrees) completed its path and 3 s hold with all 257 windows supported. Actual opening: ring 0.505 degrees, little 4.862 degrees. Ring minimum 0.411 N; board minimum 0.234 N. Its separate small_posture_qualified field is true, but posture_qualified for the larger 1/5-degree criterion stays false. The 0.5-degree ring criterion was met with negligible margin, so repeatability is not established.

Final palm gap 36.597 mm; it increased 0.191 mm. No palm or little-finger load, no lifted pickup, no cutting-ready grip. Larger opening needs a different coordinated path preserving board support. Do not promote the smaller candidate to the baseline.

Current smaller tools: run_small.py, open_small_hook.py, plan_open_small.py, search_clearance.py. Source snapshots are in native_open_02. Baseline/physics/safety unchanged; all 1,567 prior manifest entries match. Save future work separately. No native process remains active. The old viewer was closed for GPU memory; view_latest_v2.py in the separate viewing folder remains available for the prior saved run.
