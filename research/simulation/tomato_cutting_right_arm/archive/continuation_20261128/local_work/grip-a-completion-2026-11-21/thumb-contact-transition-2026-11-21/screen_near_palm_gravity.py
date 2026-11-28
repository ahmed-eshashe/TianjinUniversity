import json,itertools,numpy as np
from scipy.optimize import linprog
from wrench_model import build,CAPS,STIFF
from cooked_model import Model,R
m=Model();p=json.loads((R/'near_palm_0p5_candidate.json').read_text());b=build(m,p);A,T,G,P,q=[b[k] for k in ['A','T','G','P','q']];names=['right_rh_thumb_cmc_yaw','right_rh_thumb_cmc_pitch']+['right_rh_'+f+'_mcp_pitch' for f in ['index','middle','ring','pinky']];limits=np.array([m.hand.kin.limits[n] for n in names]);hi=np.minimum(CAPS,STIFF*(limits[:,1]-q));lo=np.maximum(-CAPS,STIFF*(limits[:,0]-q));rows=[]
for xyz in itertools.product([-1.,0.,1.],repeat=3):
 d=np.array(xyz)
 if not np.linalg.norm(d):continue
 d/=np.linalg.norm(d);sol=linprog(np.ones(A.shape[1]),A_eq=A,b_eq=-np.r_[d*m.mass*9.81,[0,0,0]],A_ub=np.r_[T,-T,G,-P@G],b_ub=np.r_[hi,-lo,[8]*len(b['contacts']),-np.array([0.,.5,.5,.5,.5,.5])],bounds=(0,None),method='highs');row=dict(gravity_unit=d.tolist(),feasible=bool(sol.success))
 if sol.success:row.update(part_load=(P@G@sol.x).tolist(),command=(q+T@sol.x/STIFF).tolist(),cost=float(sol.fun))
 rows.append(row)
(R/'near_palm_gravity_screen.json').write_text(json.dumps(dict(contacts=b['contacts'],rows=rows),indent=2));print([r for r in rows if r['feasible']])
