from cooked_model import Model,R,PALM_OFFSET
from wrench_model import build,CAPS,STIFF
from scipy.optimize import linprog
from scipy.spatial.transform import Rotation,Slerp
import numpy as np,json
m=Model();route=json.loads((R/'supported_surface_route_complete.json').read_text());base=json.loads((R.parent/'grip-a-contact-establishment-2026-11-21/endpoint_baseline.json').read_text());K0=np.eye(4);K0[:3,:3]=Rotation.from_quat(base['knife_pose_xyzw'][3:]).as_matrix();K0[:3,3]=base['knife_pose_xyzw'][:3];K0[2,3]+=.08;r0=np.array(route['baseline']['hand_rotation_in_knife']);Hrot=K0[:3,:3]@r0;goalK=np.array(route['goal']['cutting_pose']);slerp=Slerp([0,1],Rotation.from_matrix([K0[:3,:3],goalK[:3,:3]]));results={}
for mode in ['fixed_knife','fixed_wrist','rotate_to_cut']:
 rows=[];seed=np.array(base['arm_rad'])
 for p in route['rows']:
  K=K0.copy();frac=p['fraction'];rr=np.array(p['hand_rotation_in_knife']);tt=np.array(p['hand_root_in_knife_m'])
  if mode=='fixed_wrist':K[:3,:3]=Hrot@rr.T
  if mode=='rotate_to_cut':K[:3,:3]=slerp(frac).as_matrix()
  p=dict(p,cutting_pose=K.tolist());row=dict(fraction=frac,knife_pose=K.tolist())
  try:
   b=build(m,p,threshold=.0005);A,T,G,P,g,q=[b[k] for k in ['A','T','G','P','g','q']];lim=np.array([m.hand.kin.limits[n] for n in ['right_rh_thumb_cmc_yaw','right_rh_thumb_cmc_pitch']+['right_rh_'+f+'_mcp_pitch' for f in ['index','middle','ring','pinky']]]);hi=np.minimum(CAPS,STIFF*(lim[:,1]-q));lo=np.maximum(-CAPS,STIFF*(lim[:,0]-q));sol=linprog(np.ones(A.shape[1]),A_eq=A,b_eq=-np.r_[g,[0,0,0]],A_ub=np.r_[T,-T,G,-P@G],b_ub=np.r_[hi,-lo,[20]*len(b['contacts']),-np.array([0,.3,.3,.3,0,0])],bounds=(0,None),method='highs');row['feasible']=bool(sol.success)
   arm,pe,re=m.hand.kin.solve(K[:3,3]+K[:3,:3]@(tt+rr@PALM_OFFSET),K[:3,:3]@rr,seed);seed=arm;row.update(arm_rad=arm.tolist(),ik_position_error_m=pe,ik_rotation_error_rad=re)
   if sol.success:row.update(hand_command=(q+T@sol.x/STIFF).tolist(),normal_forces=(P@G@sol.x).tolist())
  except Exception as e:row.update(feasible=False,error=repr(e))
  rows.append(row)
 results[mode]=rows;print(mode,[(round(r['fraction'],2),r['feasible'],round(r.get('ik_position_error_m',9),4)) for r in rows],flush=True)
(R/'route_complete_modes_equilibrium.json').write_text(json.dumps(results,indent=2))
