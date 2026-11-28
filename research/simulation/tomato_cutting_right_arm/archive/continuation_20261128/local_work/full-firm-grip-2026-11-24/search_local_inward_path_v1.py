"""Small offline direction hypotheses, not an executable path or training."""
from recruitment_screen import *
from scipy.optimize import least_squares
from fast_full_geometry import GeometryCache
from subset_entry_force_check_v2 import check as static_check
from motion_force_check_v1 import check as moving_check
source=json.loads((P/'subset_measured_full_path_v2_preflight.json').read_text())['samples'];grid=json.loads((P/'motion_grid_v1_nodes.json').read_text());base=grid['3,0']['candidate'];g=GeometryCache();required=('thumb','index','middle','pinky');path=[];trials=[];fitcaps=caps.copy();fitcaps[2:4]=1.43
for step_index in range(11,41):
 nxt=source[step_index]['candidate'];R=np.array(base['hand_rotation_in_knife']);dr=Rotation.from_matrix(np.array(nxt['hand_rotation_in_knife'])@R.T).as_rotvec();tt=np.array(nxt['hand_root_in_knife_m']);q0=np.array(base['joint_rad']);dy=nxt['joint_rad'][0]-q0[0];K=np.array(base['cutting_pose']);accepted=None
 for rf,yf in [(1.,1.),(.5,1.),(.5,2.),(0.,2.),(0.,1.),(.25,1.),(.25,2.),(-.25,1.)]:
  RR=Rotation.from_rotvec(dr*rf).as_matrix()@R
  def unpack(z):
   q=q0.copy();q[0]+=dy*yf;q[[1,2,3,5]]=z;return q
  def residual(z):return np.array([1000*(digit_gap(RR,tt,unpack(z),p)[0]-.00005) for p in required])
  fit=least_squares(residual,np.clip(q0[[1,2,3,5]],1e-6,fitcaps[[1,2,3,5]]-1e-6),bounds=(np.full(4,1e-6),fitcaps[[1,2,3,5]]-1e-6),max_nfev=80,diff_step=1e-4);q=unpack(fit.x);c=dict(base,joint_rad=q.tolist(),hand_rotation_in_knife=RR.tolist(),hand_root_in_knife_m=tt.tolist());X=np.eye(4);X[:3,:3]=RR;X[:3,3]=tt;H=K@X;arm,pe,re=m.hand.kin.solve(H[:3,3]+H[:3,:3]@np.array([0,0,.065]),H[:3,:3],np.array(base['arm_q']));c['arm_q']=arm.tolist();static=static_check(c,required_parts=required)[0];moving=moving_check(dict(base,motion_next=c),required_parts=required)[0];geo=g.check(arm,q,K);loaded=g.check(arm,np.array(static['command']),K) if static['feasible'] else None;ok=bool(max(abs(fit.fun))<.05 and pe<.0003 and re<.003 and abs(arm[5])<=.9 and arm[1]<=1.9 and static['feasible'] and moving['feasible'] and geo['passed'] and loaded and loaded['board_gap_m']>.003 and loaded['blade_gap_m']>.002 and not loaded['self_intersections'] and not loaded['knife_nonhand_intersections']);row=dict(beta=step_index*.0025,rotation_factor=rf,yaw_factor=yf,passed=ok,static=static,moving=moving,geometry=geo,loaded=loaded,candidate=c);trials.append(row)
  if ok:accepted=row;break
 print('LOCAL_PATH',step_index,accepted is not None,flush=True)
 if accepted is None:break
 path.append(accepted);base=c
r=dict(passed=len(path)==30,path=path,trials=trials,scope='Offline adaptive direction seed from beta.025 to.1, flat knife. Requires densification and native measured-start replan; not training or grip proof.');(P/'local_inward_path_v1_report.json').write_text(json.dumps(r,indent=2));print('LOCAL_PATH_RESULT',r['passed'],len(path),flush=True)
