"""Offline diagnostic only. Does not authorize or execute a lift-before-seating sequence."""
from contact_control import *
from wrench_model import build,CAPS,STIFF
from scipy.optimize import linprog
nodes=json.loads((P/'margin_route_v4_nodes.json').read_text())['samples'];rows=[]
for i,node in enumerate(nodes):
 c=node['candidate'];b=build(m,c,threshold=.0001);A,T,PG,g,q=b['A'],b['T'],b['P']@b['G'],b['g'],b['q'];hi=np.minimum(CAPS,STIFF*(limits[:,1]-q));lo=np.maximum(-CAPS,STIFF*(limits[:,0]-q));hi[1]=min(hi[1],10*(.315-q[1]));hi[2:4]=np.minimum(hi[2:4],3*(np.minimum(1.45,q[2:4]+.1)-q[2:4]));lo[1:4]=np.maximum(lo[1:4],0);lo[4]=max(lo[4],-.028*3);hi[4]=min(hi[4],0);mins=np.array([.35 if b['audit']['right_rh_hand_base_link']['handle']['distance_m']<.0001 else 0,.5,.5,.5,.6,0]);caps=np.array([4,8,4,4,4,4]);lp=linprog(np.ones(A.shape[1]),A_eq=A,b_eq=-np.r_[g,[0,0,0]],A_ub=np.r_[T,-T,PG,-PG],b_ub=np.r_[hi,-lo,caps,-mins],bounds=(0,None),method='highs');r=dict(index=i,feasible=bool(lp.success))
 if lp.success:r.update(normal_N=(PG@lp.x).tolist(),preload_rad=(T@lp.x/STIFF).tolist())
 rows.append(r)
 if i%100==0:print(i,r['feasible'],flush=True)
(P/'air_force_safety_caps_audit.json').write_text(json.dumps(dict(samples=rows,passed=all(r['feasible'] for r in rows),scope='Offline force-only diagnosis with no board contact, existing command limits and full original ring safety cap4N, rather than experimental0.85N target cap. No raised-pose geometry/transition validation. No change to required palm-before-lift sequence and no lift executed.'),indent=2))
