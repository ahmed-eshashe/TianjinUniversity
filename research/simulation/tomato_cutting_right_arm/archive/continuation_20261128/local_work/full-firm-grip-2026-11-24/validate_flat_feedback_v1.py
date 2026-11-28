from pathlib import Path
import json,sys,numpy as np
from scipy.spatial.transform import Rotation
P=Path(__file__).resolve().parent;N=P/sys.argv[1];rows=[json.loads(x) for x in (N/'flat_entry_progress.jsonl').read_text().splitlines()];checks=[];old=None
for r in rows:
 c=r['feedback_correction'];rc=np.array(c['rotation_correction_rad']);tc=np.array(c['translation_correction_m']);servo=np.array(c['tracking_component_m']);goal=np.array(r['force_goal_N']);b=np.array(r['bias_rad']);ok=dict(rotation_cap=bool(np.linalg.norm(rc)<=np.deg2rad(1)+1e-9),translation_cap=bool(np.linalg.norm(tc)<=.0005+1e-9),component_cap=bool(np.linalg.norm(servo)<=.0005+1e-9 and 0<=c['pressure_relief_m']<=.0005+1e-9),part_goal_cap=bool(np.all(goal<=np.array([4,8,4,4,4,4]))),ring_preload_cap=bool(b[4]<=.028+1e-9),thumb_retention_cap=bool(0<=r.get('thumb_retention_extra_N',0)<=.5+1e-9))
 if old:
  oc=old['feedback_correction'];period=r['sim_s']-old['sim_s'];ok.update(rotation_rate=bool((Rotation.from_rotvec(rc)*Rotation.from_rotvec(oc['rotation_correction_rad']).inv()).magnitude()<=np.deg2rad(.5)*period+1e-9),translation_rate=bool(np.linalg.norm(tc-oc['translation_correction_m'])<=.0001*period+1e-9),component_rate=bool(np.linalg.norm(servo-oc['tracking_component_m'])<=.0001*period+1e-9),force_goal_slew=bool(np.max(abs(goal-np.array(old['force_goal_N'])))<=.025+1e-9))
 checks.append(ok);old=r
summary={key:all(c.get(key,True) for c in checks) for key in set().union(*checks)};report=dict(passed=all(summary.values()),checks=summary,pressure_settled=any(r['pressure_settled'] for r in rows),maximum_pressure_hold_s=max(r['pressure_hold_s'] for r in rows),maximum_wrist_lag_m=max(r['wrist_lag_m'] for r in rows),final_wrist_lag_m=rows[-1]['wrist_lag_m'],firm_grip_qualified=False,scope='Control-window feedback-cap audit; does not qualify palm contact or lift');(P/('FLAT_FEEDBACK_VALIDATION_'+N.name+'.json')).write_text(json.dumps(report,indent=2));print(json.dumps(report,indent=2));assert report['passed']
