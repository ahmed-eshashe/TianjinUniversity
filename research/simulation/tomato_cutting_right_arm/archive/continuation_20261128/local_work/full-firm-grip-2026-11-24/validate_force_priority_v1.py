import json,sys,numpy as np
from pathlib import Path
P=Path(__file__).resolve().parent;N=P/sys.argv[1];r=json.loads((N/'sticking_roll_result.json').read_text());prior=json.loads((N/'roll_load_result.json').read_text());ids=json.loads((N/'joint_names.json').read_text())['actor_indices'][7:];old=np.array(prior['last']['target_q'])[ids];loads=prior['samples'][-1]['loads_N'];parts=['palm','thumb','index','middle','ring','pinky'];checks=dict(no_extra_closing_when_overloaded=True,recorded_resolution_matches=True,original_hand_step=True);active=0
for row in r['samples']:
 q=np.array(row['target_q'])[ids];d=row['force_priority'];checks['recorded_resolution_matches']&=bool(np.max(abs(q-np.array(d['resolved_target_rad'])))<2e-7);checks['original_hand_step']&=bool(np.max(abs(q-old))<=.020001)
 for j in [1,2,3,5]:
  if loads[parts[j]]>row['force_goal_N'][j]+.075:checks['no_extra_closing_when_overloaded']&=bool(q[j]<=old[j]+2e-7)
 active+=len(d['indices']);old=q;loads=row['loads_N']
report=dict(passed=all(checks.values()),checks=checks,priority_corrections=active,native_stage_passed=r['passed'],firm_grip_qualified=False);(P/(N.name+'_force_priority_validation.json')).write_text(json.dumps(report,indent=2));print(json.dumps(report,indent=2))
