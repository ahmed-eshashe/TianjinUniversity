from cooked_model import Model,R
from wrench_model import build,CAPS,STIFF
from scipy.optimize import linprog
from scipy.spatial.transform import Rotation
import numpy as np,json
m=Model();route=json.loads((R/'supported_surface_route.json').read_text());base=json.loads((R.parent/'grip-a-contact-establishment-2026-11-21/endpoint_baseline.json').read_text());K=np.eye(4);K[:3,:3]=Rotation.from_quat(base['knife_pose_xyzw'][3:]).as_matrix();K[:3,3]=base['knife_pose_xyzw'][:3];K[2,3]+=.08;rows=[]
for p in route['rows']:
 p=dict(p,cutting_pose=K.tolist());row=dict(fraction=p['fraction'])
 try:
  b=build(m,p);A,T,G,P,g,q=[b[k] for k in ['A','T','G','P','g','q']];sol=linprog(np.ones(A.shape[1]),A_eq=A,b_eq=-np.r_[g,[0,0,0]],A_ub=np.r_[T,-T,G,-P@G],b_ub=np.r_[CAPS,CAPS,[20]*len(b['contacts']),-np.array([0,.3,.3,.3,0,0])],bounds=(0,None),method='highs');row['feasible']=bool(sol.success)
  if sol.success:row.update(hand_command=(q+T@sol.x/STIFF).tolist(),normal_forces=(P@G@sol.x).tolist())
 except Exception as e:row.update(feasible=False,error=repr(e))
 rows.append(row)
(R/'route_equilibrium.json').write_text(json.dumps(dict(knife_pose=K.tolist(),rows=rows),indent=2));print([(r['fraction'],r['feasible']) for r in rows])
