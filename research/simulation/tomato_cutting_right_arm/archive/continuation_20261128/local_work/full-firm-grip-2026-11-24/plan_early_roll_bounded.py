"""Offline one-degree onboard knife-roll path; fixed authored reference, not a replay qualification."""
from recruitment_screen import *
from scipy.optimize import least_squares
from scipy.spatial.transform import Slerp
from fast_full_geometry import GeometryCache
from bounded_roll_force_check import check

def plan(state,actor_ids,native_board=None,degrees=1.):
 K0=mat(state['knife_pose']);H0=mat(state['hand_pose']);X=np.linalg.inv(K0)@H0;actual=np.array(state['q'])[actor_ids[7:]];command=np.array(state['target_q'])[actor_ids[7:]];seed=np.array(state['q'])[actor_ids[:7]];end=np.array(json.loads((P/'wrapped_seating_shift12.json').read_text())[0]['cutting_pose']);rs=Slerp([0,1],Rotation.from_matrix([K0[:3,:3],end[:3,:3]]));total=float(Rotation.from_matrix(K0[:3,:3].T@end[:3,:3]).magnitude());alpha_end=np.deg2rad(degrees)/total;verts=np.concatenate(m.handle+m.blade);g=GeometryCache();rows=[]
 def unpack(z):return np.r_[actual[0],z]
 def fun(z):return np.r_[[1000*(digit_gap(X[:3,:3],X[:3,3],unpack(z),d)[0]-.00005) for d in ['thumb','index','middle','ring','pinky']],.001*(z-actual[1:])]
 fit=least_squares(fun,np.clip(actual[1:],1e-6,caps[1:]-1e-6),bounds=(np.zeros(5)+1e-6,caps[1:]-1e-6),max_nfev=80,diff_step=1e-4);q=unpack(fit.x);assert max(abs(fun(fit.x)[:5]))<.05
 bias=command-q;lower=bias-.01;lower[1:4]=0.;bounds=(np.maximum(0.,q+lower),np.minimum(caps,q+bias+.01))
 for i,alpha in enumerate(np.linspace(0,alpha_end,41)):
  K=K0.copy();K[:3,:3]=rs(alpha).as_matrix()
  if i:K[2,3]=board-min((verts@K[:3,:3].T)[:,2])
  H=K@X;seed,pe,re=m.hand.kin.solve(H[:3,3]+H[:3,:3]@np.array([0,0,.065]),H[:3,:3],seed);c=dict(joint_rad=q.tolist(),arm_q=seed.tolist(),hand_rotation_in_knife=X[:3,:3].tolist(),hand_root_in_knife_m=X[:3,3].tolist(),cutting_pose=K.tolist());force=check(c,native_board if i==0 else None,command_bounds=bounds)[0];geo=g.check(seed,q,K);loaded=g.check(seed,np.array(force['command']),K) if force['feasible'] else None;ok=bool(pe<.0003 and re<.003 and abs(seed[5])<=.9 and seed[1]<=1.9 and geo['passed'] and loaded and not loaded['self_intersections'] and not loaded['knife_nonhand_intersections'] and loaded['board_gap_m']>.003 and loaded['blade_gap_m']>.002 and np.all(np.array(force['command'])>=0) and np.all(np.array(force['command'])<=caps));rows.append(dict(degrees=float(alpha*total*180/np.pi),passed=ok,candidate=c,hand_world=H.tolist(),contact_q=q.tolist(),force=force,geometry=geo,loaded_geometry=loaded));print('EARLY_ROLL_PLAN',i,ok,force['feasible'],flush=True)
  if not ok:break
 return dict(passed=len(rows)==41 and all(r['passed'] for r in rows),samples=rows,command_bias=bias.tolist(),initial_command=command.tolist(),scope='Offline roll about authored knife reference with lowest blade point remaining on board; fixed relative hand pose. Native force/handover/roll validation required. No palm/lift qualification.')
