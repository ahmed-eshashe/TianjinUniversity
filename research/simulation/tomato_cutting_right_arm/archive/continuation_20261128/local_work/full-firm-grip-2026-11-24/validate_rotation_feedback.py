from pathlib import Path
import sys,json,numpy as np
from scipy.spatial.transform import Rotation
from bounded_wrist_rotation import MAX_RATE,MAX_ROTATION,MAX_TRANSLATION,MAX_TRANSLATION_RATE
P=Path(__file__).resolve().parent;N=P/sys.argv[1];rows=[json.loads(x) for x in (N/'inward_progress.jsonl').read_text().splitlines()];oldr=np.zeros(3);oldt=np.zeros(3);steps=[];checks=[]
for x in rows:
 c=x.get('rotation_feedback')
 if c is None:continue
 r=np.array(c['rotation_correction_rad']);t=np.array(c['translation_correction_m']);dr=float((Rotation.from_rotvec(r)*Rotation.from_rotvec(oldr).inv()).magnitude());dt=float(np.linalg.norm(t-oldt));ok=bool(dr<=MAX_RATE*.05+1e-10 and dt<=MAX_TRANSLATION_RATE*.05+1e-10 and np.linalg.norm(r)<=MAX_ROTATION+1e-10 and np.linalg.norm(t)<=MAX_TRANSLATION+1e-10);checks.append(ok);steps.append(dict(sim_s=x['sim_s'],rotation_step_rad=dr,translation_step_m=dt));oldr,oldt=r,t
report=dict(passed=bool(checks and all(checks)),windows=len(checks),maximum_rotation_rad=max((np.linalg.norm(x['rotation_feedback']['rotation_correction_rad']) for x in rows if x.get('rotation_feedback')),default=0),maximum_translation_m=max((np.linalg.norm(x['rotation_feedback']['translation_correction_m']) for x in rows if x.get('rotation_feedback')),default=0),steps=steps);(P/('ROTATION_VALIDATION_'+N.name+'.json')).write_text(json.dumps(report,indent=2));print({k:v for k,v in report.items() if k!='steps'})
