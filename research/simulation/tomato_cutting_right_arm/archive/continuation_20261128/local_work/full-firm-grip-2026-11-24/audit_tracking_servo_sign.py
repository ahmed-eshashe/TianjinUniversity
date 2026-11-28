from bounded_wrist_tracking_v2 import *
from pathlib import Path
import json
P=Path(__file__).resolve().parent;H=np.eye(4);H[:3,3]=[.03,.02,.08];K=np.eye(4);rows=[]
for board in [2.5,2.8]:
 lag=np.array([-.00002,.000115,-.000164]);actual=H.copy();actual[:3,3]-=lag;rc=tc=np.zeros(3);p=0.;errors=[]
 for i in range(800):
  r=correct(H,K,K,rc,tc,p,board,actualH=actual);command=np.array(r['hand_world']);goal=np.array(r['geometric_hand_world']);actual[:3,3]+=.15*(command[:3,3]-lag-actual[:3,3]);errors.append(float(np.linalg.norm(goal[:3,3]-actual[:3,3])));rc=np.array(r['rotation_correction_rad']);tc=np.array(r['translation_correction_m']);p=r['pressure_relief_m']
 rows.append(dict(board_N=board,initial_error_m=errors[0],final_error_m=errors[-1],final_translation=tc.tolist(),final_servo=r['tracking_component_m'],final_relief_m=p,passed=errors[-1]<1e-5))
report=dict(passed=all(x['passed'] for x in rows),scope='Synthetic compliance/sign check only, not Isaac physics or native success',samples=rows);(P/'tracking_v2_servo_sign_audit.json').write_text(json.dumps(report,indent=2));print(report)
