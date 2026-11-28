"""Offline continuous-route screen. No execution authorization by itself."""
from recruitment_screen import *
from scipy.optimize import least_squares
from scipy.spatial.transform import Slerp
from audit_connection_margin import check
sys.path.insert(0,str(D));from full_geometry import full_check
WAYPOINTS=[(0.,0.),(.0875,0.),(.125,.05),(.15,.1),(.2,.2),(.9,.9),(1.,.9),(1.,1.)] # beta(hand),alpha(knife)
def plan(state,actor_ids,report_path):
 K0=mat(state['knife_pose']);H0=mat(state['hand_pose']);X0=np.linalg.inv(K0)@H0;end=json.loads((P/'wrapped_seating_shift12.json').read_text())[0];t0=X0[:3,3];t1=np.array(end['hand_root_in_knife_m']);rs=Slerp([0,1],Rotation.from_matrix([X0[:3,:3],end['hand_rotation_in_knife']]));ks=Slerp([0,1],Rotation.from_matrix([K0[:3,:3],np.array(end['cutting_pose'])[:3,:3]]));q0=np.array(state['q'])[actor_ids[7:]];yaw0=q0[0];seed=np.array(state['q'])[actor_ids[:7]];parts=['thumb','index','middle','ring','pinky'];upper=np.array([m.hand.kin.limits[x][1] for x in ['right_rh_thumb_cmc_yaw','right_rh_thumb_cmc_pitch']+['right_rh_'+d+'_mcp_pitch' for d in parts[1:]]]);upper[1]=.315;upper[2:4]=1.43;vertices=np.concatenate(m.handle+m.blade);pairs=[WAYPOINTS[0]]
 for a,b in zip(WAYPOINTS[:-1],WAYPOINTS[1:]):
  count=int(np.ceil(np.max(np.abs(np.array(b)-a))/.0125))
  pairs.extend([tuple(np.array(a)+(np.array(b)-a)*u) for u in np.linspace(0,1,count+1)[1:]])
 rows=[];cached=json.loads((P/'staged_palm_preflight.json').read_text())['samples']
 for i,(beta,alpha) in enumerate(pairs):
  if i<len(cached) and cached[i]['passed'] and abs(cached[i]['alpha']-alpha)<1e-10 and abs(cached[i]['beta']-beta)<1e-10:
   row=cached[i];rows.append(row);q0=np.array(row['candidate']['joint_rad']);seed=np.array(row['candidate']['arm_q']);continue
  R=rs(beta).as_matrix();t=(1-beta)*t0+beta*t1;yaw=(1-beta)*yaw0+beta*end['joint_rad'][0];K=K0.copy();K[:3,:3]=ks(alpha).as_matrix();K[2,3]=board-min((vertices@K[:3,:3].T)[:,2]);
  def unpack(z):return np.r_[yaw,z]
  def fun(z):return np.r_[[1000*(digit_gap(R,t,unpack(z),d)[0]-.00005) for d in parts],.001*(z-q0[1:])]
  fit=least_squares(fun,np.clip(q0[1:],1e-6,upper[1:]-1e-6),bounds=(np.zeros(5)+1e-6,upper[1:]-1e-6),max_nfev=80,diff_step=1e-4);q=unpack(fit.x);fit_ok=max(abs(fun(fit.x)[:5]))<.05;q0=q;X=np.eye(4);X[:3,:3]=R;X[:3,3]=t;H=K@X;arm,pe,re=m.hand.kin.solve(H[:3,3]+H[:3,:3]@np.array([0,0,.065]),H[:3,:3],seed);seed=arm;c=dict(joint_rad=q.tolist(),arm_q=arm.tolist(),hand_rotation_in_knife=R.tolist(),hand_root_in_knife_m=t.tolist(),cutting_pose=K.tolist());forces=check(c);geo=full_check(arm,q,K);loaded=full_check(arm,np.array(forces[0]['command']),K) if forces[0]['feasible'] else None;ok=bool(fit_ok and pe<.0003 and re<.003 and abs(arm[5])<=.9 and arm[1]<=1.9 and geo['passed'] and forces[0]['feasible'] and loaded and not loaded['self_intersections'] and not loaded['knife_nonhand_intersections'] and loaded['board_gap_m']>.003 and loaded['blade_gap_m']>.002 and forces[0]['opposition']<-.5);row=dict(index=i,beta=float(beta),alpha=float(alpha),candidate=c,passed=ok,nominal_geometry=geo,loaded_geometry=loaded,force=forces,palm_gap_m=m.audit(R,t,q)['right_rh_hand_base_link']['handle']['distance_m']);rows.append(row);Path(report_path).write_text(json.dumps(dict(executable=False,complete=len(rows)==len(pairs) and all(x['passed'] for x in rows),expected_count=len(pairs),samples=rows,scope='Discrete offline nominal, force and loaded checks only; continuous handover, feedback envelope and native validation required.'),indent=2));print(i,beta,alpha,ok,forces[0]['feasible'],geo['board_gap_m'],flush=True)
  if not ok:break
 return rows
if __name__=='__main__':
 source=json.loads((P/'native_recruitment_10/recruitment_result.json').read_text());assert source['passed'];plan(source['last'],ids,P/'staged_palm_preflight_v2.json')
