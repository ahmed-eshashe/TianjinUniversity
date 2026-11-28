from contact_control import *
from wrench_model import build,CAPS,STIFF
from scipy.optimize import linprog
c=json.loads((P/'margin_route_v4_nodes.json').read_text())['samples'][-1]['candidate'];b=build(m,c,threshold=.0001);A,T,PG,g,q=b['A'],b['T'],b['P']@b['G'],b['g'],b['q'];hi=np.minimum(CAPS,STIFF*(limits[:,1]-q));lo=np.maximum(-CAPS,STIFF*(limits[:,0]-q));hi[1]=min(hi[1],10*(.315-q[1]));hi[2:4]=np.minimum(hi[2:4],3*(np.minimum(1.45,q[2:4]+.1)-q[2:4]));lo[1:4]=np.maximum(lo[1:4],0);lo[4]=max(lo[4],-.028*3);hi[4]=min(hi[4],0);mins=np.array([.35,.5,.5,.5,.6,0]);rows=[]
for ringcap in [.65,.85,1.,2.,4.]:
 for presolve in [True,False]:
  upper=np.array([4.,8.,4.,4.,ringcap,4.]);ub=np.r_[T,-T,PG,-PG];rhs=np.r_[hi,-lo,upper,-mins];eqrhs=-np.r_[g,[0,0,0]];lp=linprog(np.ones(A.shape[1]),A_eq=A,b_eq=eqrhs,A_ub=ub,b_ub=rhs,bounds=(0,None),method='highs',options={'presolve':presolve});r=dict(ringcap=ringcap,presolve=presolve,status=lp.status,message=lp.message)
  if lp.success:r.update(normal_N=(PG@lp.x).tolist(),eq_residual=float(np.max(abs(A@lp.x-eqrhs))),max_inequality_violation=float(np.max(ub@lp.x-rhs)),minimum_weight=float(lp.x.min()))
  rows.append(r);print(r,flush=True)
(P/'air_solver_diagnosis.json').write_text(json.dumps(dict(samples=rows,contacts=b['contacts'],palm_gap_m=b['audit']['right_rh_hand_base_link']['handle']['distance_m']),indent=2))
