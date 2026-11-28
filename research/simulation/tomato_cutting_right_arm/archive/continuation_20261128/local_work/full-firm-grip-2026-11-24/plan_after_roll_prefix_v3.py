"""Offline candidate continuation: modest relative-hand seating plus two degrees of roll."""
from recruitment_screen import *
from scipy.optimize import least_squares
from scipy.spatial.transform import Slerp
from fast_full_geometry import GeometryCache
from roll_bounded_robust_force_check import check

def plan(state,actor_ids):
 K0=mat(state['knife_pose']);H0=mat(state['hand_pose']);X0=np.linalg.inv(K0)@H0;end=json.loads((P/'wrapped_seating_shift12.json').read_text())[0];endK=np.array(end['cutting_pose']);rs=Slerp([0,1],Rotation.from_matrix([X0[:3,:3],end['hand_rotation_in_knife']]));ks=Slerp([0,1],Rotation.from_matrix([K0[:3,:3],endK[:3,:3]]));total=float(Rotation.from_matrix(K0[:3,:3].T@endK[:3,:3]).magnitude());q0=np.array(state['q'])[actor_ids[7:]];q=q0.copy();seed=np.array(state['q'])[actor_ids[:7]];verts=np.concatenate(m.handle+m.blade);g=GeometryCache();rows=[]
 for u in np.linspace(0,1,41):
  beta=.05*u;alpha=np.deg2rad(2.)/total*u;R=rs(beta).as_matrix();t=(1-beta)*X0[:3,3]+beta*np.array(end['hand_root_in_knife_m']);yaw=(1-beta)*q0[0]+beta*end['joint_rad'][0];prior=q.copy()
  def unpack(z):return np.r_[yaw,z]
  def fun(z):return np.r_[[1000*(digit_gap(R,t,unpack(z),d)[0]-.00005) for d in ['thumb','index','middle','ring','pinky']],.001*(z-prior[1:])]
  fit=least_squares(fun,np.clip(q[1:],1e-6,caps[1:]-1e-6),bounds=(np.zeros(5)+1e-6,caps[1:]-1e-6),max_nfev=80,diff_step=1e-4);q=unpack(fit.x);K=K0.copy();K[:3,:3]=ks(alpha).as_matrix()
  if u:K[2,3]=board-min((verts@K[:3,:3].T)[:,2])
  X=np.eye(4);X[:3,:3]=R;X[:3,3]=t;H=K@X;seed,pe,re=m.hand.kin.solve(H[:3,3]+H[:3,:3]@np.array([0,0,.065]),H[:3,:3],seed);c=dict(joint_rad=q.tolist(),arm_q=seed.tolist(),hand_rotation_in_knife=R.tolist(),hand_root_in_knife_m=t.tolist(),cutting_pose=K.tolist());force=check(c)[0];geo=g.check(seed,q,K);loaded=g.check(seed,np.array(force['command']),K) if force['feasible'] else None;ok=bool(max(abs(fun(fit.x)[:5]))<.05 and pe<.0003 and re<.003 and abs(seed[5])<=.9 and seed[1]<=1.9 and geo['passed'] and loaded and not loaded['self_intersections'] and not loaded['knife_nonhand_intersections'] and loaded['board_gap_m']>.003 and loaded['blade_gap_m']>.002 and np.all(np.array(force['command'])<=caps) and force['command'][4]-q[4]<=.028+1e-10);rows.append(dict(u=float(u),beta=float(beta),additional_roll_deg=float(2*u),passed=ok,candidate=c,hand_world=H.tolist(),force=force,geometry=geo,loaded=loaded,palm_gap_m=m.audit(R,t,q)['right_rh_hand_base_link']['handle']['distance_m']));print('AFTER_ROLL_PLAN',u,ok,force['feasible'],flush=True)
  if not ok:break
 return dict(passed=len(rows)==41 and all(r['passed'] for r in rows),samples=rows,scope='Offline predicted continuation only; actual one-degree roll and fresh measured-start planning required before execution')
if __name__=='__main__':
 prior=json.loads((P/'plan_early_roll_robust_native13.json').read_text());assert prior['passed'];end=prior['samples'][-1];s=json.loads((P/'native_recruitment_13/recruitment_result.json').read_text())['last'];K=np.array(end['candidate']['cutting_pose']);H=np.array(end['hand_world']);s['knife_pose']=np.r_[K[:3,3],Rotation.from_matrix(K[:3,:3]).as_quat()].tolist();s['hand_pose']=np.r_[H[:3,3],Rotation.from_matrix(H[:3,:3]).as_quat()].tolist();q=np.array(s['q']);q[ids[:7]]=end['candidate']['arm_q'];q[ids[7:]]=end['contact_q'];s['q']=q.tolist();r=plan(s,ids);(P/'after_roll_bounded_predicted_preflight_v3.json').write_text(json.dumps(r,indent=2));print('RESULT',r['passed'])
