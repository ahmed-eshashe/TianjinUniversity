"""Independent audit of recorded correction components and both wrist-error definitions."""
from pathlib import Path
import json,sys,numpy as np
P=Path(__file__).resolve().parent;N=P/sys.argv[1];rows=[json.loads(x) for x in (N/'inward_progress.jsonl').read_text().splitlines()];old=np.zeros(3);old_servo=np.zeros(3);old_relief=0.;checks=[];stats=[]
for row in rows:
 c=row.get('rotation_feedback')
 if not c or 'tracking_component_m' not in c:continue
 t=np.array(c['translation_correction_m']);servo=np.array(c['tracking_component_m']);relief=c['pressure_relief_m'];goal=np.array(c['geometric_hand_world']);command=np.array(c['hand_world']);actual=np.array(row['hand_pose'])[:3];dt=.05;ok=bool(np.linalg.norm(t)<=.0005+1e-10 and np.linalg.norm(t-old)<=.0001*dt+1e-10 and np.linalg.norm(servo)<=.0005+1e-10 and np.linalg.norm(servo-old_servo)<=.0001*dt+1e-10 and 0<=relief<=.0005+1e-10 and abs(relief-old_relief)<=.0001*dt+1e-10 and np.linalg.norm(t-servo-np.array([0,0,relief]))<1e-12 and np.linalg.norm(command[:3,3]-goal[:3,3]-servo)<1e-12 and abs(np.linalg.norm(actual-goal[:3,3])-row['wrist_position_lag_m'])<1e-12 and abs(np.linalg.norm(actual-command[:3,3])-row['command_position_lag_m'])<1e-12);checks.append(ok);stats.append(dict(sim_s=row['sim_s'],passed=ok,total_norm_m=float(np.linalg.norm(t)),servo_norm_m=float(np.linalg.norm(servo)),relief_m=relief));old,old_servo,old_relief=t,servo,relief
report=dict(passed=bool(checks and all(checks)),windows=len(checks),checks=stats,scope='Component bounds and actual/geometric/command error audit; not grip qualification');(P/('TRACKING_COMPONENT_VALIDATION_'+N.name+'.json')).write_text(json.dumps(report,indent=2));print({k:v for k,v in report.items() if k!='checks'})
