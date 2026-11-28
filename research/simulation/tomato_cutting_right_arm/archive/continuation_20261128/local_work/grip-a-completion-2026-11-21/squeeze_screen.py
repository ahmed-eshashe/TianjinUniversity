from wrench_model import Model,build,STIFF,CAPS
from cooked_model import R
from scipy.optimize import linprog
import json,numpy as np
m=Model();p=json.loads((R/'cooked_candidate.json').read_text());b=build(m,p);A,T,G,P,g,q=[b[k] for k in ['A','T','G','P','g','q']];rows=[]
for preload in [.5,1,1.5,2,3,4]:
 sol=linprog(np.ones(A.shape[1]),A_eq=A,b_eq=-np.r_[g,[0,0,0]],A_ub=np.r_[T,-T,G,-P@G],b_ub=np.r_[CAPS,CAPS,[20]*len(b['contacts']),-np.array([.5,.5,preload,preload,preload,preload])],bounds=(0,None),method='highs');row=dict(preload=preload,feasible=bool(sol.success))
 if sol.success:row.update(command=(q+T@sol.x/STIFF).tolist(),forces=(P@G@sol.x).tolist(),torques=(T@sol.x).tolist())
 rows.append(row)
(R/'squeeze_screen.json').write_text(json.dumps(rows,indent=2));print(rows)
