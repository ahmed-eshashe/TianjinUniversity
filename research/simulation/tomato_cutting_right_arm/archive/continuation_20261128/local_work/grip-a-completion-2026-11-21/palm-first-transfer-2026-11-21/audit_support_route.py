import json,numpy as np
from scipy.optimize import linprog
from cooked_model import Model,R
from wrench_model import build,CAPS,STIFF
m=Model();route=json.loads((R/'palm_first_route_v3.json').read_text());rows=[]
for node in route['nodes']:
 p=node['candidate'];row=dict(node=node['node'],geometry_gate=node['geometry_gate'])
 try:
  b=build(m,p);A,T,G,P,g,q=[b[k] for k in ['A','T','G','P','g','q']];names=['right_rh_thumb_cmc_yaw','right_rh_thumb_cmc_pitch']+['right_rh_'+f+'_mcp_pitch' for f in ['index','middle','ring','pinky']];lim=np.array([m.hand.kin.limits[n] for n in names]);hi=np.minimum(CAPS,STIFF*(lim[:,1]-q));lo=np.maximum(-CAPS,STIFF*(lim[:,0]-q));caps=[8 if c['part']=='thumb' else 4 for c in b['contacts']];checks=[]
  for excl in [-1,2,3,4,5]:
   mins=np.array([0.,.5,.35,.35,.35,.35]);
   if excl!=-1:mins[excl]=0
   s=linprog(np.ones(A.shape[1]),A_eq=A,b_eq=-np.r_[g,[0,0,0]],A_ub=np.r_[T,-T,G,-P@G],b_ub=np.r_[hi,-lo,caps,-mins],bounds=(0,None),method='highs');c=dict(excluded=excl,feasible=bool(s.success),minimum_part_load_N=mins.tolist())
   if s.success:c.update(part_load_N=(P@G@s.x).tolist(),hand_command=(q+T@s.x/STIFF).tolist())
   checks.append(c)
  row['checks']=checks
 except Exception as e:row['error']=repr(e)
 rows.append(row);print(row['node'],[(c['excluded'],c['feasible']) for c in row.get('checks',[])],flush=True)
(R/'route_support_audit.json').write_text(json.dumps(dict(scope='Static gravity feasibility with original actuator limits and current experimental thumb 8 N/finger 4 N soft caps. At least three fingers >0.3 N; no native validation.',nodes=rows),indent=2))
