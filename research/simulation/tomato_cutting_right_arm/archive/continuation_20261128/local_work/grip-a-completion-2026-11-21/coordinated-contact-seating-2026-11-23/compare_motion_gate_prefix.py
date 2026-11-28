from pathlib import Path
import json,numpy as np,sys
P=Path(__file__).resolve().parent;name=sys.argv[1];a=[json.loads(x) for x in (P/'native_observed_board_entry_19/palm_progress.jsonl').read_text().splitlines()];b=[json.loads(x) for x in (P/name/'palm_progress.jsonl').read_text().splitlines()];first_pause=next((i for i,r in enumerate(b) if r['wrist_motion_paused_for_ring_high']),len(b));count=min(first_pause,len(a),len(b));keys=['elapsed_s','sim_s','path_fraction','knife_pose','hand_pose','q','target_q','board_support_N','loads_N'];differences=[]
for i in range(count):
 changed=[k for k in keys if a[i][k]!=b[i][k]]
 if changed:differences.append(dict(index=i,changed_fields=changed))
report=dict(reference='native_observed_board_entry_19',candidate=name,windows_before_first_pause=count,first_pause_index=None if first_pause==len(b) else first_pause,identical_common_state_records=not differences,different_windows=len(differences),first_differences=differences[:10],scope='Recorded prefix equivalence only. Exact equality supports matching pre-pause states, not general robustness or success.');(P/(name+'_prefix_equivalence.json')).write_text(json.dumps(report,indent=2));print(json.dumps(report,indent=2))
