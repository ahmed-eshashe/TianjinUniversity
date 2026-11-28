import json,numpy as np
from scipy.optimize import linprog
from scipy.spatial.transform import Rotation
from cooked_model import Model,R
from wrench_model import build,CAPS,STIFF
m=Model();route=json.loads((R/'supported_surface_route_complete.json').read_text());base=json.loads((R.parent/'grip-a-contact-establishment-2026-11-21/endpoint_baseline.json').read_text());K0=Rotation.from_quat(base['knife_pose_xyzw'][3:]).as_matrix();limits=np.array([m.hand.kin.limits[n] for n in ['right_rh_thumb_cmc_yaw','right_rh_thumb_cmc_pitch']+['right_rh_'+f+'_mcp_pitch' for f in ['index','middle','ring','pinky']]]);cache=[]
for p in route['rows']:
 p=dict(p,cutting_pose=np.eye(4).tolist());cache.append(build(m,p,threshold=.0005))
results=[]
for roll in [0,30,60,90,120,150,180,210,240,270,300,330]:
 kr=K0@Rotation.from_euler('x',roll,degrees=True).as_matrix();g=kr.T@np.array([0,0,-m.mass*9.81]);rows=[]
 for p,b in zip(route['rows'],cache):
  A,T,G,P,q=[b[k] for k in ['A','T','G','P','q']];hi=np.minimum(CAPS,STIFF*(limits[:,1]-q));lo=np.maximum(-CAPS,STIFF*(limits[:,0]-q));sol=linprog(np.ones(A.shape[1]),A_eq=A,b_eq=-np.r_[g,[0,0,0]],A_ub=np.r_[T,-T,G,-P@G],b_ub=np.r_[hi,-lo,[20]*len(b['contacts']),-np.array([0,.6,.6,.6,0,0])],bounds=(0,None),method='highs');row=dict(fraction=p['fraction'],feasible=bool(sol.success))
  if sol.success:row.update(hand_command=(q+T@sol.x/STIFF).tolist(),normal_forces=(P@G@sol.x).tolist())
  rows.append(row)
 results.append(dict(roll_deg=roll,knife_rotation=kr.tolist(),feasible_count=sum(r['feasible'] for r in rows),rows=rows));print(roll,results[-1]['feasible_count'],flush=True)
(R/'gravity_orientation_screen.json').write_text(json.dumps(results,indent=2))
