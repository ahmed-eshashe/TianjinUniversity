import json,numpy as np
from scipy.optimize import linprog
from transition_checks import m,R,limits
from wrench_model import CAPS,STIFF
from wrench_cone_resolution import build
node=json.loads((R/'force_aware_seating_route.json').read_text())['nodes'][-1];c=node['candidate'];K=np.array(c['cutting_pose']);H=m.hand.kin.transforms(node['audit']['arm_q'])[m.hand.kin.hand_path];rel=np.linalg.inv(K)@H;c=dict(c,hand_rotation_in_knife=rel[:3,:3].tolist(),hand_root_in_knife_m=rel[:3,3].tolist());out=[]
for rays in [8,16,32,64]:
 b=build(m,c,rays=rays);A,T,G,P,g,q=[b[k] for k in ['A','T','G','P','g','q']];hi=np.minimum(CAPS,STIFF*(limits[:,1]-q));lo=np.maximum(-CAPS,STIFF*(limits[:,0]-q));lp=linprog(np.ones(A.shape[1]),A_eq=A,b_eq=-np.r_[g,[0,0,0]],A_ub=np.r_[T,-T,P@G,-P@G],b_ub=np.r_[hi,-lo,[4,8,4,4,4,4],[0,-.3,-.3,-.3,-.3,0]],bounds=(0,None),method='highs');row=dict(rays=rays,feasible=bool(lp.success),friction_coefficient=.6)
 if lp.success:
  ratios=[]
  for j,contact in enumerate(b['contacts']):
   f=A[:3,j*rays:(j+1)*rays]@lp.x[j*rays:(j+1)*rays];n=np.array(contact['normal']);fn=-f@n;ratios.append(float(np.linalg.norm(f+fn*n)/fn) if fn>1e-9 else 0.)
  row.update(part_normal_N=(P@G@lp.x).tolist(),joint_torque_Nm=(T@lp.x).tolist(),max_friction_ratio=max(ratios),equilibrium_residual=float(max(abs(A@lp.x+np.r_[g,[0,0,0]]))))
 out.append(row);print(row,flush=True)
(R/'cone_resolution_audit.json').write_text(json.dumps(dict(scope='Offline approximation audit only. Friction coefficient, force bounds and motor torque caps unchanged. No simulation setting changed.',cases=out),indent=2))
