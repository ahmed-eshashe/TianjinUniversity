import json,numpy as np
from scipy.optimize import least_squares
from scipy.spatial.transform import Rotation
from cooked_model import Model,R,PALM_OFFSET
from wrench_model import analyze
m=Model();p=json.loads((R/'thumb_feature_close_candidate.json').read_text());s=json.loads((R/'thumb_feature_hold_32b.json').read_text());r=np.array(p['hand_rotation_in_knife']);t=np.array(p['hand_root_in_knife_m']);hc=(m.handle[0].min(0)+m.handle[0].max(0))/2;K0=Rotation.from_quat(s['knife_pose_xyzw'][3:]).as_matrix();g0=K0.T@np.array([0,0,-1.]);kin=m.hand.kin;kin.lower[-2:]=np.maximum(kin.lower[-2:],-.85);kin.upper[-2:]=np.minimum(kin.upper[-2:],.85);rows=[]
for direction in [[0.,1.,0.],[0.,-1.,0.],[0.,0.,1.]]:
 Kbase=K0@Rotation.align_vectors([g0],[direction])[0].as_matrix();pp=dict(p,cutting_pose=np.block([[Kbase,np.zeros((3,1))],[np.zeros((1,3)),np.ones((1,1))]]).tolist());force=analyze(m,pp,part_min=[0,.7,.7,.7,.7,.7]);grav=force['cases'][0]
 if not grav['feasible']:rows.append(dict(direction=direction,gravity_feasible=False));continue
 if grav['part_normal_N'][1]>8 or max(grav['part_normal_N'][2:])>4:rows.append(dict(direction=direction,gravity_feasible=False,reason='Exceeds existing experimental soft load cap'));continue
 for yaw in [0.,1.57,-1.57]:
  lo=np.r_[-np.pi,kin.lower+.002];hi=np.r_[np.pi,kin.upper-.002];seed=np.clip(np.r_[yaw,s['arm_rad']],lo+1e-5,hi-1e-5)
  def state(x):
   K=Rotation.from_euler('z',x[0]).as_matrix()@Kbase;pos,hr=kin.pose(x[1:]);root=pos-hr@PALM_OFFSET;kt=root-K@t;center=kt+K@hc;return K,kt,center,hr
  def fun(x):
   K,kt,center,hr=state(x);return np.r_[3*(center-[-.05,-.7,.3]),.4*Rotation.from_matrix(hr@(K@r).T).as_rotvec(),.00001*(x[1:]-np.array(s['arm_rad']))]
  sol=least_squares(fun,seed,bounds=(lo,hi),max_nfev=200,ftol=1e-10,xtol=1e-10,gtol=1e-10);K,kt,center,hr=state(sol.x);rows.append(dict(direction=direction,gravity_feasible=True,force_audit=force,orientation_error_rad=float(Rotation.from_matrix(hr@(K@r).T).magnitude()),center_error_m=float(np.linalg.norm(center-[-.05,-.7,.3])),knife_pose_xyzw=np.r_[kt,Rotation.from_matrix(K).as_quat()].tolist(),arm_rad=sol.x[1:].tolist(),hand_command=grav['hand_command'],min_knife_world_z=float(min((v@K.T+kt)[:,2].min() for v in m.handle+m.blade))))
(R/'transverse_hold_candidates.json').write_text(json.dumps(rows,indent=2));print([{k:v for k,v in x.items() if k!='force_audit'} for x in rows])
