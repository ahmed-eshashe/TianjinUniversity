"""Offline earlier-roll screen from relocated-thumb acquisition. No simulation changes."""
from recruitment_screen import *
from scipy.optimize import least_squares
from scipy.spatial.transform import Slerp
from audit_connection_margin import check
from fast_full_geometry import GeometryCache
state=json.loads((P/'checkpoint_wrist_13/checkpoint_hold_result.json').read_text())['last'];K0=mat(state['knife_pose']);X0=np.linalg.inv(K0)@mat(state['hand_pose']);end=json.loads((P/'wrapped_seating_shift12.json').read_text())[0];rs=Slerp([0,1],Rotation.from_matrix([X0[:3,:3],end['hand_rotation_in_knife']]));ks=Slerp([0,1],Rotation.from_matrix([K0[:3,:3],np.array(end['cutting_pose'])[:3,:3]]));q0=np.array(state['q'])[ids[7:]];seed=np.array(state['q'])[ids[:7]];g=GeometryCache();vertices=np.concatenate(m.handle+m.blade);rows=[]
for beta in [0.,.005,.01,.025,.05,.075]:
 R=rs(beta).as_matrix();t=(1-beta)*X0[:3,3]+beta*np.array(end['hand_root_in_knife_m']);yaw=(1-beta)*q0[0]+beta*end['joint_rad'][0]
 def unpack(z):return np.r_[yaw,z]
 def fun(z):return np.r_[[1000*(digit_gap(R,t,unpack(z),d)[0]-.00005) for d in ['thumb','index','middle','ring','pinky']],.001*(z-q0[1:])]
 fit=least_squares(fun,q0[1:],bounds=(np.zeros(5)+1e-6,caps[1:]-1e-6),max_nfev=80,diff_step=1e-4);q=unpack(fit.x)
 for alpha in [.001,.005,.01,.025,.05]:
  K=K0.copy();K[:3,:3]=ks(alpha).as_matrix();K[2,3]=board-min((vertices@K[:3,:3].T)[:,2]);X=np.eye(4);X[:3,:3]=R;X[:3,3]=t;H=K@X;arm,pe,re=m.hand.kin.solve(H[:3,3]+H[:3,:3]@np.array([0,0,.065]),H[:3,:3],seed);c=dict(joint_rad=q.tolist(),arm_q=arm.tolist(),hand_rotation_in_knife=R.tolist(),hand_root_in_knife_m=t.tolist(),cutting_pose=K.tolist());force=check(c);geo=g.check(arm,q,K);loaded=g.check(arm,np.array(force[0]['command']),K) if force[0]['feasible'] else None;ok=bool(max(abs(fun(fit.x)[:5]))<.05 and pe<.0003 and re<.003 and abs(arm[5])<=.9 and arm[1]<=1.9 and geo['passed'] and loaded and not loaded['self_intersections'] and not loaded['knife_nonhand_intersections'] and loaded['board_gap_m']>.003 and loaded['blade_gap_m']>.002 and force[0]['opposition']<-.5);rows.append(dict(beta=beta,alpha=alpha,passed=ok,candidate=c,force=force,geometry=geo,loaded=loaded));print(beta,alpha,ok,force[0]['feasible'],flush=True)
 (P/'early_roll_relocated_screen.json').write_text(json.dumps(dict(scope='Offline screening only; no native proof',samples=rows),indent=2))
