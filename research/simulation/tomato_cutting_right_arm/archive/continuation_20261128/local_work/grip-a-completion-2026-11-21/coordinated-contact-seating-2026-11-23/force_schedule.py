"""Offline feasible force targets under unchanged force/torque limits."""
from contact_control import *
from wrench_model import build,CAPS,STIFF
from scipy.optimize import linprog

def solve(c,desired):
 b=build(m,c,threshold=.0001);A,T,G,PG,g,q=b['A'],b['T'],b['G'],b['P']@b['G'],b['g'],b['q'];nw=A.shape[1];hi=np.minimum(CAPS,STIFF*(limits[:,1]-q));lo=np.maximum(-CAPS,STIFF*(limits[:,0]-q));lo[1:4]=np.maximum(lo[1:4],0.);lo[4]=max(lo[4],-.028*3);hi[4]=min(hi[4],0.);gap=b['audit']['right_rh_hand_base_link']['handle']['distance_m'];mins=np.array([.35 if gap<.0001 else 0.,.35,.35,.35,.5,0.]);caps=np.array([4.,8.,4.,4.,.65,4.]);B=np.r_[T,-T,PG,-PG];rhs=np.r_[hi,-lo,caps,-mins];BB=np.c_[B,np.zeros((B.shape[0],6))];BB=np.r_[BB,np.c_[PG,-np.eye(6)],np.c_[-PG,-np.eye(6)]];rhs=np.r_[rhs,desired,-np.array(desired)];eq=np.c_[A,np.zeros((6,6))];lp=linprog(np.r_[np.ones(nw),10*np.ones(6)],A_ub=BB,b_ub=rhs,A_eq=eq,b_eq=-np.r_[g,[0,0,0]],bounds=(0,None),method='highs');out=dict(feasible=bool(lp.success),palm_gap_m=gap,desired_part_normal_N=list(desired),minimum_part_normal_N=mins.tolist(),existing_caps_N=[4,8,4,4,4,4],ring_target_band_N=[.5,.65])
 if lp.success:out.update(part_normal_N=(PG@lp.x[:nw]).tolist(),joint_torque_Nm=(T@lp.x[:nw]).tolist(),preload_rad=(T@lp.x[:nw]/STIFF).tolist())
 return out
if __name__=='__main__':
 route=json.loads((P.parent/'palm-force-clearance-2026-11-22/repaired_sampled_route.json').read_text())['samples'];desired=[0.,2.4,1.4,1.3,.55,0.];rows=[]
 for i,node in enumerate(route):
  r=solve(node['candidate'],desired);r['index']=i;rows.append(r)
  if r['feasible']:desired=r['part_normal_N']
  print(i,r['feasible'],r.get('part_normal_N'),flush=True)
 (P/'force_schedule_audit.json').write_text(json.dumps(dict(samples=rows,passed=all(x['feasible'] for x in rows),scope='Offline only; extra force margins and ring target band are stricter than existing safety stops; no altered physics or native execution'),indent=2))
