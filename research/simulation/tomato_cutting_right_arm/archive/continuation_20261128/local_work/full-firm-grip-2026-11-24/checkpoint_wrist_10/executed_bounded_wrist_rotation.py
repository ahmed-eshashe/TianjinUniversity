"""Early-entry orientation feedback within the existing rotation/translation caps."""
import numpy as np
from scipy.spatial.transform import Rotation
MAX_ROTATION=np.deg2rad(1.)
MAX_RATE=np.deg2rad(.5)
MAX_TRANSLATION=.0005
MAX_TRANSLATION_RATE=.0001

def correct(nominalH,expectedK,actualK,previous_rotation,previous_translation,dt=.05):
 H=np.array(nominalH).copy();H[:3,:3]=Rotation.from_matrix(H[:3,:3]).as_matrix();pivot=np.array(expectedK)[:3,3];old=np.array(previous_rotation);old_t=np.array(previous_translation);error=Rotation.from_matrix(np.array(expectedK)[:3,:3]@np.array(actualK)[:3,:3].T).as_rotvec();increment=.5*dt*error;length=np.linalg.norm(increment)
 if length>MAX_RATE*dt:increment*=MAX_RATE*dt/length
 def candidate(fraction):
  rc=(Rotation.from_rotvec(fraction*increment)*Rotation.from_rotvec(old)).as_rotvec();Q=Rotation.from_rotvec(rc).as_matrix();p=pivot+Q@(H[:3,3]-pivot);tc=p-H[:3,3];angle=float((Rotation.from_rotvec(rc)*Rotation.from_rotvec(old).inv()).magnitude());ok=bool(np.linalg.norm(rc)<=MAX_ROTATION+1e-12 and np.linalg.norm(tc)<=MAX_TRANSLATION+1e-12 and angle<=MAX_RATE*dt+1e-12 and np.linalg.norm(tc-old_t)<=MAX_TRANSLATION_RATE*dt+1e-12);out=H.copy();out[:3,3]=p;out[:3,:3]=Q@H[:3,:3];return ok,rc,tc,out
 assert candidate(0.)[0],'Nominal motion cannot retain feedback within original limits'
 lo,hi=0.,1.
 if candidate(hi)[0]:lo=hi
 else:
  for _ in range(35):
   mid=(lo+hi)/2
   if candidate(mid)[0]:lo=mid
   else:hi=mid
 ok,rc,tc,out=candidate(lo);assert ok
 return dict(hand_world=out.tolist(),rotation_correction_rad=rc.tolist(),translation_correction_m=tc.tolist(),error_world_rad=error.tolist(),accepted_fraction=lo,rotation_cap_rad=MAX_ROTATION,rotation_rate_cap_rad_s=MAX_RATE,translation_cap_m=MAX_TRANSLATION,translation_rate_cap_m_s=MAX_TRANSLATION_RATE)

if __name__=='__main__':
 import json
 from pathlib import Path
 P=Path(__file__).resolve().parent;H=np.eye(4);H[:3,3]=[.03,.02,.08];K=np.eye(4);rows=[]
 for error in [np.zeros(3),np.array([0.,0.,.0048]),np.array([.04,-.03,.05])]:
  actual=K.copy();actual[:3,:3]=Rotation.from_rotvec(error).as_matrix();rc=np.zeros(3);tc=np.zeros(3);max_angle=max_shift=0.
  for _ in range(200):
   r=correct(H,K,actual,rc,tc);newrc=np.array(r['rotation_correction_rad']);newtc=np.array(r['translation_correction_m']);angle=float((Rotation.from_rotvec(newrc)*Rotation.from_rotvec(rc).inv()).magnitude());shift=float(np.linalg.norm(newtc-tc));max_angle=max(max_angle,angle);max_shift=max(max_shift,shift);assert angle<=MAX_RATE*.05+1e-10 and shift<=MAX_TRANSLATION_RATE*.05+1e-10;assert np.linalg.norm(newrc)<=MAX_ROTATION+1e-10 and np.linalg.norm(newtc)<=MAX_TRANSLATION+1e-10;rc,tc=newrc,newtc
  rows.append(dict(error=error.tolist(),maximum_angle_step_rad=max_angle,maximum_translation_step_m=max_shift,final_rotation_rad=rc.tolist(),final_translation_m=tc.tolist()))
 (P/'bounded_rotation_limits_audit.json').write_text(json.dumps(dict(passed=True,samples=rows),indent=2));print(rows)
