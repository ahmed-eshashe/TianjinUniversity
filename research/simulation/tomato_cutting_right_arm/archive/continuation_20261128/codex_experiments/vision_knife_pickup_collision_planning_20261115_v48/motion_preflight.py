"""Conservative commanded-joint corridor; not a general mesh collision certificate."""
import numpy as np
from scipy.spatial.transform import Rotation,Slerp
from reach_kinematics import PALM_OFFSET
WRIST_LIMIT=.9
SHOULDER_LIMIT=1.9

def check_corridor(q):
 q=np.asarray(q)
 return bool(np.isfinite(q).all() and abs(q[5])<=WRIST_LIMIT+1e-8 and q[1]<=SHOULDER_LIMIT+1e-8)

def preflight(kin,initial,preq,pre,contact,lift,via_transfer=True):
 rows=[];seed=np.asarray(preq).copy()
 for u in np.linspace(0,1,81):
  q=np.asarray(initial)*(1-u)+np.asarray(preq)*u
  rows.append(dict(segment='approach',u=float(u),q=q.tolist(),position_error_m=0.,rotation_error_rad=0.))
 mid=contact.copy();mid[2,3]+=.012
 segments=[('descend',pre,contact)]+([('initial_lift',contact,mid),('lift',mid,lift)] if via_transfer else [('lift',contact,lift)])
 for label,start,end in segments:
  orientations=Slerp([0,1],Rotation.from_matrix([start[:3,:3],end[:3,:3]]))
  for u in np.linspace(0,1,81):
   b=u*u*u*(10-15*u+6*u*u);position=start[:3,3]*(1-b)+end[:3,3]*b;orientation=orientations(b).as_matrix();seed,pe,re=kin.solve(position+orientation@PALM_OFFSET,orientation,seed)
   rows.append(dict(segment=label,u=float(u),q=seed.tolist(),position_error_m=pe,rotation_error_rad=re))
   if pe>.0003 or re>.003:return dict(accepted=False,reason='Full-path IK accuracy',failed=rows[-1],samples=rows,not_general_collision_certificate=True)
 violations=[r for r in rows if not check_corridor(r['q'])]
 return dict(accepted=not violations,reason='Conservative wrist/shoulder travel corridor' if violations else None,failed=violations[0] if violations else None,samples=rows,maximum_wrist_abs_rad=max(abs(r['q'][5]) for r in rows),maximum_shoulder_rad=max(r['q'][1] for r in rows),commanded_wrist_limit_rad=WRIST_LIMIT,commanded_shoulder_limit_rad=SHOULDER_LIMIT,scope='Command-space preflight only; unchanged native contacts/stops remain authoritative. No physical joint limits, collisions or grip parameters changed.',not_general_collision_certificate=True)
