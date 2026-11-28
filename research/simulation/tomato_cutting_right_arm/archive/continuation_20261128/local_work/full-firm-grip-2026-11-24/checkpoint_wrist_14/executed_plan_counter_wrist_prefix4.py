"""Four millimetres with counter-pitch wrist motion and progressive finger wrapping."""
from recruitment_screen import *
from scipy.optimize import brentq,least_squares
from scipy.spatial.transform import Slerp
from fast_full_geometry import GeometryCache

def plan(state,actor_ids):
 K=mat(state['knife_pose']);H=mat(state['hand_pose']);X=np.linalg.inv(K)@H;R0=X[:3,:3];t0=X[:3,3];q=np.array(state['q'])[actor_ids[7:]];command=np.array(state['target_q'])[actor_ids[7:]];seed=np.array(state['q'])[actor_ids[:7]];end=json.loads((P/'wrapped_seating_shift12.json').read_text())[0];rs=Slerp([0,1],Rotation.from_matrix([R0,end['hand_rotation_in_knife']]));tend=np.array(end['hand_root_in_knife_m']);yaw0=q[0];parts=['thumb','index','middle','ring','pinky'];g=GeometryCache();rows=[];bias=None
 def pose(beta):
  R=rs(beta).as_matrix();rv=Rotation.from_matrix(K[:3,:3]@R@R0.T@K[:3,:3].T).as_rotvec();rv[1]*=-.5;R=K[:3,:3].T@Rotation.from_rotvec(rv).as_matrix()@K[:3,:3]@R0;shift=K[:3,:3]@(beta*(tend-t0));shift[2]*=1.5;return R,t0+K[:3,:3].T@shift
 def palm_gap(beta):
  R,t=pose(beta);w=m.world(R,t,q)['right_rh_hand_base_link'];return min(convex_distance(v,h)['distance_m'] for v in w for h in m.handle)
 gap0=palm_gap(0.);assert gap0-palm_gap(.15)>.004,'Audited first wrist segment too short'
 for distance in np.linspace(0,.004,41):
  beta=0. if distance==0 else brentq(lambda u:gap0-palm_gap(u)-distance,0.,.15,xtol=1e-10);R,t=pose(beta);yaw=(1-beta)*yaw0+beta*end['joint_rad'][0];prior=q.copy()
  def unpack(z):return np.r_[yaw,z]
  def fun(z):return np.r_[[1000*(digit_gap(R,t,unpack(z),part)[0]-.00005) for part in parts],.001*(z-prior[1:])]
  fit=least_squares(fun,np.clip(q[1:],1e-6,caps[1:]-1e-6),bounds=(np.zeros(5)+1e-6,caps[1:]-1e-6),max_nfev=80,diff_step=1e-4);q=unpack(fit.x)
  if bias is None:bias=command-q
  cmd=q+bias;rel=np.eye(4);rel[:3,:3]=R;rel[:3,3]=t;HH=K@rel;seed,pe,re=m.hand.kin.solve(HH[:3,3]+HH[:3,:3]@np.array([0,0,.065]),HH[:3,:3],seed);nom=g.check(seed,q,K);loaded=g.check(seed,cmd,K);ok=bool(max(abs(fun(fit.x)[:5]))<.05 and nom['passed'] and pe<.0003 and re<.003 and abs(seed[5])<=.9 and seed[1]<=1.9 and not loaded['self_intersections'] and not loaded['knife_nonhand_intersections'] and loaded['board_gap_m']>.003 and loaded['blade_gap_m']>.002 and np.all(cmd>=0) and np.all(cmd<=caps));rows.append(dict(distance_m=float(distance),beta=float(beta),arm_q=seed.tolist(),contact_q=q.tolist(),hand_command=cmd.tolist(),hand_world=HH.tolist(),full_geometry=nom,loaded_board_gap_m=loaded['board_gap_m'],loaded_blade_gap_m=loaded['blade_gap_m'],loaded_geometry=loaded,passed=ok));print('WRIST_PREFIX_PLAN',distance,beta,ok,flush=True)
  if not ok:break
 return dict(passed=len(rows)==41 and all(r['passed'] for r in rows),samples=rows,command_bias=bias.tolist(),initial_command=command.tolist(),scope='Isolated4mm planned palm-gap reduction with wrist rotation and translation, knife fixed; geometry only, live force/loaded checks andnativequalification mandatory.')
if __name__=='__main__':
 s=json.loads((P/'checkpoint_wrist_03/checkpoint_hold_result.json').read_text())['last'];r=plan(s,ids);(P/'counter_wrist_prefix4_preflight.json').write_text(json.dumps(r,indent=2))
