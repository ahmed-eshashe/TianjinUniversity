"""Offline feasible force targets under unchanged force/torque limits."""
from contact_control import *
from wrench_model import build,CAPS,STIFF
from scipy.optimize import linprog

def solve(c,desired,board_min=.30,ring_min=.5,ring_max=.65):
 b=build(m,c,threshold=.0001);A,T,G,PG,g,q=b['A'],b['T'],b['G'],b['P']@b['G'],b['g'],b['q'];K=np.array(c['cutting_pose']);verts=np.concatenate(m.handle+m.blade);world=verts@K[:3,:3].T+K[:3,3];config=json.loads(__import__('cooked_model').W.joinpath('scene_config.json').read_text());bounds=np.array(config['board_world_bounds']);assert abs(world[:,2].min()-bounds[1,2])<1e-7;ids=[i for i in np.flatnonzero(world[:,2]<=world[:,2].min()+1e-7) if np.all(world[i,:2]>=bounds[0,:2]+.001) and np.all(world[i,:2]<=bounds[1,:2]-.001)];assert ids;normal=K[:3,:3].T@np.array([0.,0.,1.]);Bboard=np.array([np.r_[normal,np.cross(verts[i]-m.com,normal)] for i in ids]).T;nhand=A.shape[1];A=np.c_[A,Bboard];T=np.c_[T,np.zeros((6,len(ids)))];PG=np.c_[PG,np.zeros((6,len(ids)))];br=np.r_[np.zeros(nhand),np.ones(len(ids))];nw=A.shape[1];hi=np.minimum(CAPS,STIFF*(limits[:,1]-q));lo=np.maximum(-CAPS,STIFF*(limits[:,0]-q));lo[4]=max(lo[4],-.028*3);hi[4]=min(hi[4],0.);gap=b['audit']['right_rh_hand_base_link']['handle']['distance_m'];mins=np.array([.35 if gap<.0001 else 0.,.35,.35,.35,ring_min,0.]);caps=np.array([4.,8.,4.,4.,ring_max,4.]);B=np.r_[T,-T,PG,-PG,br[None],-br[None]];rhs=np.r_[hi,-lo,caps,-mins,4.,-board_min];BB=np.c_[B,np.zeros((B.shape[0],6))];BB=np.r_[BB,np.c_[PG,-np.eye(6)],np.c_[-PG,-np.eye(6)]];rhs=np.r_[rhs,desired,-np.array(desired)];eq=np.c_[A,np.zeros((6,6))];lp=linprog(np.r_[np.ones(nw),10*np.ones(6)],A_ub=BB,b_ub=rhs,A_eq=eq,b_eq=-np.r_[g,[0,0,0]],bounds=(0,None),method='highs');out=dict(feasible=bool(lp.success),palm_gap_m=gap,desired_part_normal_N=list(desired),minimum_part_normal_N=mins.tolist(),existing_caps_N=[4,8,4,4,4,4],ring_target_band_N=[.5,.65])
 if lp.success:out.update(part_normal_N=(PG@lp.x[:nw]).tolist(),joint_torque_Nm=(T@lp.x[:nw]).tolist(),preload_rad=(T@lp.x[:nw]/STIFF).tolist(),board_normal_N=float(br@lp.x[:nw]))
 return out

if __name__=='__main__':
 route=json.loads((P.parent/'palm-force-clearance-2026-11-22/repaired_sampled_route.json').read_text())['samples'];rows=[]
 for i in [0,1,4,7,17,58,76,90,95,97,98,107,160,162]:
  r=dict(index=i)
  for name,params in [('current',{}),('board_floor',dict(board_min=.05)),('ring_range',dict(ring_min=.30001,ring_max=4)),('both',dict(board_min=.05,ring_min=.30001,ring_max=4))]:
   r[name]=solve(route[i]['candidate'],[0,2.4,1.4,1.3,.55,0],**params)
  rows.append(r);print(i,[(k,v.get('feasible')) for k,v in r.items() if isinstance(v,dict)],flush=True)
 (P/'diagnostic_board_allocation.json').write_text(json.dumps(dict(samples=rows,scope='Sensitivity analysis only. No native limit or target modifications.'),indent=2))
