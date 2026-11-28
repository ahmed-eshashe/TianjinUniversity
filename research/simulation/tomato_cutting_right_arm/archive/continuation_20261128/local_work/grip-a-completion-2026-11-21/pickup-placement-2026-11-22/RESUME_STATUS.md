# Resume — closer initial pickup placement

Read PLACEMENT_REPORT.md, VALIDATION_51.json and source_patch_verification.json.

Run 51 pickup_placement_51: original pickup PASSED at revised starting placement; gap at completed pickup 35.727 mm versus run48 baseline 38.860 mm (3.134 mm closer, single trial). Thumb/index/middle support preserved throughout subsequent sampled continuation. Palm not loaded. Ring continuation FAILED after 15.642 s: support below 0.3 N for >0.2 s, longest qualifying hold2.1 s vs required3 s. Ring target saturated at existing post-contact lower bound1.205876 rad. Do not relabel as full success or promote to baseline.

Run49 native failed original balance before lift. Run50 is geometry-only and failed thumb/board clearance; never launched. Run51 uses original rotation candidate7.5deg with nominal sideways term2mm and screened preshape, no extra thumb yaw. Original physics/controller/sequence/limits unchanged. Position calibration applied through isolated hook; original controller file unchanged.

Next: stabilise ring contact at this revised live geometry under unchanged thresholds, then repeat and screen a supported palm approach. Prior palm endpoint still violates exact initial-lift envelope42.429mm/34.321deg vs10mm/15deg. Never reset/bypass it. Keep previous run48 baseline successful ring prefix preserved.

No native or offline jobs remain running. Save future code/results under new names. No training or demonstration collection. No additional cache cleanup needed or performed.
