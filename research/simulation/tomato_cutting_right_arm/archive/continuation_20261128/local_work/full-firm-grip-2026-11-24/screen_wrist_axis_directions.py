"""Offline alternative initial wrist directions, preserving board/knife and command bounds."""
from recruitment_screen import *
from scipy.spatial.transform import Slerp
from scipy.optimize import brentq,least_squares
from fast_full_geometry import GeometryCache
from observed_board_force_check import check
source=P/'checkpoint_wrist_03';prior=json.loads((source/'checkpoint_hold_result.json').read_text());state=prior['last'];K=mat(state['knife_pose']);H=mat(state['hand_pose']);X=np.linalg.inv(K)@H;end=json.loads((P/'wrapped_seating_shift12.json').read_text())[0];R0=X[:3,:3];rs=Slerp([0,1],Rotation.from_matrix([R0,end['hand_rotation_in_knife']]));t0=X[:3,3];t1=np.array(end['hand_root_in_knife_m']);q0=np.array(state['q'])[ids[7:]];cmd=np.array(state['target_q'])[ids[7:]];seed0=np.array(state['q'])[ids[:7]];parts=['thumb','index','middle','ring','pinky'];g=GeometryCache();initial_plan=json.loads((source/'live_inward_plan.json').read_text());bias=np.array(initial_plan['command_bias']);native_board=dict(knife_pose=state['knife_pose'],contacts=prior['samples'][-1]['board_contacts']);rows=[]
def gap(R,t):return min(convex_distance(v,h)['distance_m'] for v in m.world(R,t,q0)['right_rh_hand_base_link'] for h in m.handle)
g0=gap(R0,t0)
for yscale,zscale in [(0.,.25),(.5,.25),(0.,.5),(.5,.5),(0.,1.),(.5,1.)]:
 rr=1.
 def pose(beta):
  R=rs(rr*beta).as_matrix();rv=Rotation.from_matrix(K[:3,:3]@R@R0.T@K[:3,:3].T).as_rotvec();rv[1]*=yscale;R=K[:3,:3].T@Rotation.from_rotvec(rv).as_matrix()@K[:3,:3]@R0;translation=K[:3,:3]@(beta*(t1-t0));translation[2]*=zscale;t=t0+K[:3,:3].T@translation;return R,t
 grid=np.linspace(0,min(.2,1/rr),41);gs=[g0-gap(*pose(b))-.004 for b in grid];bracket=next(((a,b) for a,b,fa,fb in zip(grid,grid[1:],gs,gs[1:]) if fa*fb<0),None)
 if bracket is None:rows.append(dict(rotation_ratio=rr,world_y_rotation_scale=yscale,world_z_scale=zscale,passed=False,reason='No4mm palm-gap root'));continue
 beta=brentq(lambda b:g0-gap(*pose(b))-.004,*bracket);q=q0.copy();seed=seed0.copy();nodes=[]
 for b in np.linspace(0,beta,11):
  R,t=pose(b);yaw=(1-b)*q0[0]+b*end['joint_rad'][0]
  def unpack(z):return np.r_[yaw,z]
  def fun(z):return np.r_[[1000*(digit_gap(R,t,unpack(z),part)[0]-.00005) for part in parts],.001*(z-q[1:])]
  fit=least_squares(fun,np.clip(q[1:],1e-6,caps[1:]-1e-6),bounds=(np.zeros(5)+1e-6,caps[1:]-1e-6),max_nfev=60,diff_step=1e-4);q=unpack(fit.x);Xn=np.eye(4);Xn[:3,:3]=R;Xn[:3,3]=t;HH=K@Xn;seed,pe,re=m.hand.kin.solve(HH[:3,3]+HH[:3,:3]@np.array([0,0,.065]),HH[:3,:3],seed);geo=g.check(seed,q+bias,K);candidate=dict(cutting_pose=K.tolist(),joint_rad=q.tolist(),hand_rotation_in_knife=R.tolist(),hand_root_in_knife_m=t.tolist());force=check(candidate,native_board)[0];ok=bool(max(abs(fun(fit.x)[:5]))<.05 and pe<.0003 and re<.003 and abs(seed[5])<=.9 and seed[1]<=1.9 and not geo['self_intersections'] and not geo['knife_nonhand_intersections'] and geo['board_gap_m']>.003 and geo['blade_gap_m']>.002 and np.all(q+bias>=0) and np.all(q+bias<=caps) and force['feasible']);nodes.append(dict(beta=float(b),candidate=candidate,arm_q=seed.tolist(),hand_world=HH.tolist(),passed=ok,geometry=geo,force=force,contact_error_mm=float(max(abs(fun(fit.x)[:5])))))
  if not ok:break
 row=dict(rotation_ratio=rr,world_y_rotation_scale=yscale,world_z_scale=zscale,end_beta=float(beta),passed=len(nodes)==11 and all(n['passed'] for n in nodes),nodes=nodes);rows.append(row);print(yscale,zscale,row['passed'],len(nodes),flush=True);(P/'alternative_wrist_axis_directions.json').write_text(json.dumps(dict(scope='Offline screening only; no execution qualification',samples=rows),indent=2))
(P/'alternative_wrist_axis_directions.json').write_text(json.dumps(dict(scope='Offline screening only; no execution qualification',samples=rows),indent=2))
