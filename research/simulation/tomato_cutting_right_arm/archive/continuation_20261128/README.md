# Right-hand continuation archive — 28 November 2026

This snapshot preserves work since the 14 November repository update, including learning-readiness review, recorder repairs/validation, the six-episode development pilot, natural-grip feasibility, isolated grip controllers, failed trials, supported-roll evidence, and viewing tools.

**A full firm palm-supported grip has not been achieved. No training is authorized.** No simulator was launched for this publication. A process check on 28 November found no Isaac Sim experiment running. Historical CURRENT_STATUS/session/PID files are archival evidence and may falsely say a run is active; do not resume automatically.

- `MANIFEST.json`: every inventoried project file, original absolute path, inclusion/local-only disposition, and hashes for included bytes. Identical previously published experiment files point to their existing repository paths.
- `RESULTS_INDEX.json`: compact, mechanically extracted result summaries with source hashes. These are not independent validation or claims of success.
- `local_work/`: source, documents and compact evidence from `/home/omen/Documents/ChatGPT/shahod work`.
- `codex_experiments/`: additional knife experiment material, including the original-controller/evaluation lineage.
- `continuation_notes/`: saved continuation documents.
- `SNAPSHOT_STATUS.md`: current result disposition, including the final unattended result.
- `archive_snapshot.py`: exact publication procedure; it only copies/encodes files, never imports a controller or simulator.

Text evidence larger than 32 KiB is losslessly gzip encoded (`.json.gz`, `.jsonl.gz`, etc.). Read with `gzip.open(path, 'rt')`; do not execute archived launchers just to inspect results. SHA-256 values in the manifest bind original and encoded bytes. Historical scripts retain original absolute imports and are **not a portable install**.

The established archive policy is retained: source/docs and text <=2 MiB, with complete result JSON additionally included up to64 MiB. Large USD assets, recordings, arrays, huge traces and unselected media stay on the laptop and are indexed, not silently discarded. Dependencies/caches are excluded. No source workspace, baseline, physics setting, safety threshold or original recording was changed by publication. Historical artifacts and unvalidated prepared launchers are included for provenance, not as recommendations.

Read `SNAPSHOT_STATUS.md` before using historical status files. The progress archive was pushed first. The subsequent Sol handoff is in `../../docs/handoffs/SOL_START_HERE_20261128.md`, with a detailed evidence map and a zero-simulation current budget.
