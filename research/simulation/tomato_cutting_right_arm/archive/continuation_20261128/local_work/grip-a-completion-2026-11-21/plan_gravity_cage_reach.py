import json,numpy as np
from scipy.optimize import least_squares
from scipy.spatial.transform import Rotation
from cooked_model import Model,R,PALM_OFFSET
m=Model();kin=m.hand.kin;kin.upper[1]=min(kin.upper[1],1.9);kin.upper[3]=min(kin.upper[3],2.2);kin.lower[-2:]=np.maximum(kin.lower[-2:],-.85);kin.upper[-2:]=np.minimum(kin.upper[-2:],.85)
p=json.loads((R/'side_cage_candidate.json').read_text());r=np.array(p['hand_rotation_in_knife']);t=np.array(p['hand_root_in_knife_m']);hc=(m.handle[0].min(0)+m.handle[0].max(0))/2;start=json.loads((R/'side_cage_hold_17.json').read_text());screen=json.loads((R/'cage_gravity_seating_screen.json').read_text())['rows'];rows=[]
for roll in [240,210,270]:
 s=next(x for x in screen if x['roll_deg']==roll);K0=np.array(s['knife_rotation'])
 for yaw in [0,1.57,-1.57]:
  lo=np.r_[-3.14,kin.lower+.02];hi=np.r_[3.14,kin.upper-.02];x0=np.clip(np.r_[yaw,start['arm_rad']],lo+1e-6,hi-1e-6)
  def state(x):
   K=Rotation.from_euler('z',x[0]).as_matrix()@K0;pos,hr=kin.pose(x[1:]);root=pos-hr@PALM_OFFSET;kt=root-K@t;center=kt+K@hc;return K,kt,center,hr
  def fun(x):
   K,kt,center,hr=state(x);return np.r_[3*(center-[-.05,-.7,.3]),.4*Rotation.from_matrix(hr@(K@r).T).as_rotvec(),.00001*(x[1:]-np.array(start['arm_rad']))]
  sol=least_squares(fun,x0,bounds=(lo,hi),max_nfev=180,ftol=1e-10,xtol=1e-10,gtol=1e-10);K,kt,center,hr=state(sol.x);err=float(Rotation.from_matrix(hr@(K@r).T).magnitude());row=dict(roll_deg=roll,yaw_seed=yaw,orientation_error_rad=err,center_error_m=float(np.linalg.norm(center-[-.05,-.7,.3])),knife_pose_xyzw=np.r_[kt,Rotation.from_matrix(K).as_quat()].tolist(),arm_rad=sol.x[1:].tolist(),hand_command=s['hand_command'],gravity_toward_palm=s['gravity_toward_palm']);rows.append(row);print(roll,yaw,row['center_error_m'],err,flush=True)
(R/'gravity_cage_reach_candidates.json').write_text(json.dumps(rows,indent=2))
