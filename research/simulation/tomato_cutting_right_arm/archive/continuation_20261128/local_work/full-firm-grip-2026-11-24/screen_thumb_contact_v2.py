"""Offline thumb contact relocation; no simulator/physics/controller mutation."""
from recruitment_screen import *
from scipy.optimize import brentq
from fast_full_geometry import GeometryCache
from observed_board_force_check import check
prior=json.loads((P/'checkpoint_wrist_03/checkpoint_hold_result.json').read_text());state=prior['last'];K=mat(state['knife_pose']);H=mat(state['hand_pose']);X=np.linalg.inv(K)@H;R=X[:3,:3];t=X[:3,3];q0=np.array(state['q'])[ids[7:]];command0=np.array(state['target_q'])[ids[7:]];arm=np.array(state['q'])[ids[:7]];g=GeometryCache();rows=[];native_board=dict(knife_pose=state['knife_pose'],contacts=prior['samples'][-1]['board_contacts']);initial=json.loads((P/'checkpoint_wrist_03/live_inward_plan.json').read_text());bias=np.array(initial['command_bias']);q0=np.array(initial['samples'][0]['contact_q']);index=m.audit(R,t,q0)['right_rh_index_distal']['handle'];ni=(np.array(index['a_m'])-index['b_m']);ni/=np.linalg.norm(ni)
for yaw in np.unique(np.r_[np.linspace(.65,1.25,61),q0[0]]):
 q=q0.copy();q[0]=yaw
 def err(pitch):
  q[1]=pitch;return digit_gap(R,t,q,'thumb')[0]-.00005
 grid=np.linspace(.02,.315,61);values=[err(v) for v in grid];roots=[]
 for a,b,fa,fb in zip(grid,grid[1:],values,values[1:]):
  if fa*fb<0:roots.append(brentq(err,a,b,xtol=1e-10))
 if not roots:continue
 q[1]=min(roots,key=lambda x:abs(x-q0[1]));a=m.audit(R,t,q)['right_rh_thumb_distal']['handle'];n=np.array(a['a_m'])-a['b_m'];n/=np.linalg.norm(n);geo=g.check(arm,q,K);cmd=q+bias;loaded=g.check(arm,cmd,K);candidate=dict(cutting_pose=K.tolist(),joint_rad=q.tolist(),hand_rotation_in_knife=R.tolist(),hand_root_in_knife_m=t.tolist());force=check(candidate,native_board)[0];contact_body=digit_gap(R,t,q,'thumb')[1];ok=bool(contact_body=='right_rh_thumb_distal' and geo['passed'] and not loaded['self_intersections'] and not loaded['knife_nonhand_intersections'] and loaded['board_gap_m']>.003 and loaded['blade_gap_m']>.002 and np.all(cmd<=caps) and force['feasible']);rows.append(dict(contact_body=contact_body,yaw_rad=float(yaw),pitch_rad=float(q[1]),contact_local_m=a['b_m'],thumb_normal_local=n.tolist(),opposition=float(n@ni),passed=ok,geometry=geo,loaded_geometry=loaded,force=force,candidate=candidate));print(round(yaw,4),round(q[1],4),ok,round(float(n@ni),4),a['b_m'],flush=True)
(P/'thumb_contact_relocation_screen_v2.json').write_text(json.dumps(dict(scope='Offline candidate scan only, native contact/handover validation mandatory',samples=rows),indent=2))
