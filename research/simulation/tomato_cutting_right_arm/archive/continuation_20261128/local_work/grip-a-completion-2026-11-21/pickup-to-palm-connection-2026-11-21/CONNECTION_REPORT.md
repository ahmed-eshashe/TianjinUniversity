# Continuous pickup-to-palm connection review — 22 November 2026

The first segment now passes in Isaac Sim: the unchanged original pickup continues into ring-finger recruitment without resetting the hand or knife, losing the original thumb/index/middle support, or touching the board. Full palm seating is NOT achieved. No training or demonstration collection was started.

## Native evidence

- Run 45: original pickup succeeded; a continuation-hook namespace error stopped before new-finger motion. Fixed only in isolated tools.
- Run 46: disk exhaustion interrupted the original pickup. Not a completed grip test. Partial outputs preserved; recovery details in RUN46_DISK_INTERRUPTION.json.
- Run 47: original pickup plus 20-second ring approach retained original support throughout, but ring load remained below the unchanged 0.3 N support gate. Failed qualification, preserved.
- Run 48 (`pickup_ring_preload_48`): allowed up to another 0.005 rad of ring opening preload only after detected contact. Original thumb/index/middle pressure controller, all original physics and guards retained. Ring target advances by 0.0002 rad per control interval below 0.35 N and unloads above 0.4 N; original force safety limits are unchanged. Passed the predeclared three-second thumb/index/middle/ring support hold.

Run 48 continuous extension lasted 14.163 seconds after the 26.887-second baseline pickup. All 284 recorded control samples retained original supporting contacts (first sample is a partial averaging interval). The final 60 full control windows satisfy the three-second support criterion. Final means: thumb 2.985 N, index 1.651 N, middle 1.484 N, ring 0.397 N; palm and pinky zero. Minimum ring force across the qualified hold was 0.318 N. Peak guarded continuation force 3.206 N. Final original retention metrics: 0.717 mm grip-point displacement and 2.250 degrees rotation. This is a single successful run, not a repeatability qualification.

IMPORTANT: each run's original `result.json` reports baseline pickup success only. Use `bridge_result.json` for continuation outcome. Run 48's `executed_hook.py` matches its launch snapshot. Run 47 has a documented pre-execution hook revision; its executed_hook.py is authoritative.

## Why the full transition remains blocked

The earlier initialized palm-supported target (previous run 44) cannot simply be appended under the current original retention guard. Against run 48's exact saved initial-lift reference and fixed grip point, that target requires 41.926 mm displacement and 33.213 degrees rotation. The preserved limits are 10 mm and 15 degrees. We did not reset the reference, bypass a guard, move the knife artificially, or execute that transition.

Offline geometry suggests a 2 mm thumb-contact advance away from the blade could improve clearance. It has NOT been executed or validated under load. A refined 0.5 mm-step palm-approach search, based on run 47 geometry and this hypothetical thumb shift, passes geometry for 18 nodes (palm gap reduced from about 40.37 to 31.37 mm). Node 19 fails contact-position/palm-gap tolerances. Node 6 also fails the conservative gravity-support calculation, despite later nodes being feasible. Thus no continuous supported route is qualified. These searches are not native trajectories and do not replace the failed gates. Their model uses simplified contact features and conservative friction; infeasibility is not proof that all alternative grasps are impossible.

## Next engineering work

1. Use the successful live recruitment as a verified prefix, but independently repeat it before calling it reliable.
2. Re-plan an isolated pickup approach/contact placement so the handle begins closer to the desired palm-relative pose before the initial-lift reference is established. Alternatively search for a palm-supported endpoint within the existing reference envelope. Keep the original baseline intact.
3. Check complete swept collision geometry, thumb/blade clearance, opposing loaded contacts, actuator feasibility, and the exact 10 mm / 15 degree retention metrics before native execution.
4. Execute only a fully screened small prefix; recompute from its actual live state. Do not run the rejected offline paths or treat saved initialized palm closure as a completed pickup.
5. Require sustained palm support before any supporting-finger redistribution, then repeat and perform separately gated cutting-load tests. Training and demonstration collection remain off.

## Preservation and storage

`VALIDATION.json` verifies 217 baseline/source/asset files and 102 prior-turn artifacts unchanged. The executed baseline source differs only by the appended isolated hook after its original pickup sequence. Original argument differences are output location and disabled demonstration recording. New diagnostic images and telemetry are isolated here. Existing recordings were not edited. Disk space recovered independently to about 90 GB; no additional cache deletion occurred in this turn, and the pending 6 GB cleanup request is no longer needed.

Current successful native image: `pickup_ring_preload_48/final_review.png` (lifted supported grip, not palm seating).
