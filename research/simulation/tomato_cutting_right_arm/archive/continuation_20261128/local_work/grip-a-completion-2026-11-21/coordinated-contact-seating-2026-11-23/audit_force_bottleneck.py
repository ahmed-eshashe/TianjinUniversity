"""Diagnostic LP sensitivity only; does not alter native safety/controller."""
from force_schedule import *

def probe(c,minimum=.35,ring_min=.5,ring_max=.65):
 b=build(m,c,threshold=.0001);A,T,PG,g,q=b['A'],b['T'],b['P']@b['G'],b['g'],b['q'];hi=np.minimum(CAPS,STIFF*(limits[:,1]-q));lo=np.maximum(-CAPS,STIFF*(limits[:,0]-q));lo[1:4]=np.maximum(lo[1:4],0.);lo[4]=max(lo[4],-.084);hi[4]=min(hi[4],0.);gap=b['audit']['right_rh_hand_base_link']['handle']['distance_m'];mins=np.array([minimum if gap<.0001 else 0,minimum,minimum,minimum,ring_min,0]);caps=np.array([4,8,4,4,ring_max,4]);lp=linprog(PG[4]+1e-5*np.ones(A.shape[1]),A_ub=np.r_[T,-T,PG,-PG],b_ub=np.r_[hi,-lo,caps,-mins],A_eq=A,b_eq=-np.r_[g,[0,0,0]],bounds=(0,None),method='highs');r=dict(feasible=bool(lp.success))
 if lp.success:r.update(part_normal_N=(PG@lp.x).tolist(),torques_Nm=(T@lp.x).tolist())
 return r
route=json.loads((P.parent/'palm-force-clearance-2026-11-22/repaired_sampled_route.json').read_text())['samples'];rows=[]
for i in [0,90,94,95,100,107,120,140,160,161,162]:
 c=route[i]['candidate'];r=dict(index=i,original_band=probe(c),reduced_extra_margin=probe(c,minimum=.30001),ring_hard_caps=probe(c,ring_max=4),hard_support_only=probe(c,minimum=.30001,ring_min=.30001,ring_max=4));rows.append(r);print(i,r,flush=True)
(P/'force_bottleneck_audit.json').write_text(json.dumps(dict(samples=rows,scope='Offline diagnostic only. Expanded ring range is not approved for execution and native limits are unchanged.'),indent=2))
