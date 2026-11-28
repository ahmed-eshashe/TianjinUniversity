# Delayed ring/little closing — 24 November 2026

The isolated sequence now reaches with the ring and little fingers open, moves the hand10mm upward while the knife stays on the board, then closes those fingers to measured handle contact. It does not pre-curl them during the reach. This addresses the board obstruction in the former fixed-wrist closing arc.

Native trial02 passed a continuous3s two-finger hold: ring0.31265N, little0.30604N. Minimum measured board clearance during curling was2.28558mm; maximum knife displacement0.574µm and rotation0.000011rad relative to the fixed pre-motion reference. Both fingers remained open through the reach and upward repositioning.582control windows were recorded for the new segment. Original actor function checks, baseline hashes, material/solver snapshots, command slew, force, board and blade-clearance checks passed. Launch arguments differ only in output directory. No training, demonstration collection, attachment, scene edits or commanded knife motion.

This is a partial-contact result: thumb, index, middle and palm forces remain0N. The knife remains supported by the board. It is not a qualified full grip, palm seating, transfer or lift. Next is thumb opposition and the remaining supporting contacts, while preserving this open approach and board-clearing path.

Trial01 used a conservative0.004rad preload allowance and established stable but light contacts (ring0.095N,little0.076N). It ended without meeting the0.3N-per-finger hold target. Trial02 allowed up to0.016rad preload after a separate17-sample loaded-command geometry audit, with the same0.0002rad/control near-contact increment and unchanged force/motor/slew limits. Actual commands remained below the original stored grasp commands. The two runs had identical open-reach results and matched through the first462new-segment records before preload responses diverged. This is one successful trial, not repeatability qualification.

Preflight covered62full-robot geometry samples plus the preload envelope, and was repeated on the live arrival state. Discrete preflight alone is not a continuous collision proof; native clearance and force monitoring were retained. See CONTROL_SCOPE.md for state-specific controller limits and nominal versus feedback motion.

Evidence: VALIDATION_native_delayed_closure_02.json; native_delayed_closure_02/delayed_closure_result.json; live_closure_plan.json within that run; path_preflight.json; preload_016_audit.json. Both native output folders are preserved with SHA256 manifests. The first trial remains intact.

Viewer: view_delayed_closure.py opens recorded body motion in Isaac Sim using only an anonymous USD session layer. It does not step physics or save the scene. Use Restart to watch the open reach, wrist reposition and delayed closure; Final contacts pauses at the resulting pose. Native simulation has finished; only viewing is active.
