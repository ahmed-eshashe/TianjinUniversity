# Resume — pickup connection

Read CONNECTION_REPORT.md and VALIDATION.json. Latest native run 48 pickup_ring_preload_48 PASSES original pickup -> ring recruitment -> 3-second thumb/index/middle/ring support, without reset or original support loss. Palm remains unloaded. Full pickup-to-palm NOT achieved. Baseline, physics, and safety thresholds unchanged; no training or demo collection.

The prior initialized palm target is outside the preserved exact initial-lift retention envelope: 41.926 mm / 33.213 degrees versus 10 mm / 15 degrees. Do not bypass or recenter this guard. Next investigate separate initial pickup placement or another palm target compatible with those limits. The 2 mm thumb slide is OFFLINE ONLY. Refined palm path fails force at node 6 and geometry at node 19; do not execute it.

Run 48 hook and wrapper: pickup_ring_preload_hook_48.py and native_pickup_ring_preload_48.py. Preserve these and all outputs. New changes must use new filenames/output tags. Single native run at a time. Original result.json reports pickup only; bridge_result.json reports continuation. All native and offline jobs finished. No additional pip cache cleanup was performed; about 90 GB free, so earlier pending cleanup request no longer needed.
