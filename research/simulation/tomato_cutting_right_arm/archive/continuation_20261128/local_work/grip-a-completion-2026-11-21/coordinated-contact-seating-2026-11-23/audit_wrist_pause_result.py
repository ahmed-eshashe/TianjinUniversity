from pathlib import Path
import json,sys,numpy as np
P=Path(__file__).resolve().parent;run=P/sys.argv[1];rows=[json.loads(x) for x in (run/'palm_progress.jsonl').read_text().splitlines()];ids=json.loads((run/'joint_names.json').read_text())['actor_indices'][:7];checks=[]
for a,b in zip(rows,rows[1:]):
 if not b['wrist_motion_paused_for_ring_high']:continue
 delta=float(np.max(abs(np.array(b['target_q'])[ids]-np.array(a['target_q'])[ids])));progress=float(b['path_fraction']-a['path_fraction']);checks.append(dict(sim_s=b['sim_s'],arm_command_change_rad=delta,path_fraction_change=progress,passed=bool(delta<1e-7 and abs(progress)<1e-10)))
report=dict(paused_windows=len(checks),all_pause_checks_passed=all(r['passed'] for r in checks),maximum_paused_arm_command_change_rad=max([r['arm_command_change_rad'] for r in checks],default=0.),samples=checks,scope='Actual logged command continuity and path pause; no claim of grip qualification.');(P/(run.name+'_wrist_pause_audit.json')).write_text(json.dumps(report,indent=2));print(json.dumps({k:v for k,v in report.items() if k!='samples'},indent=2))
