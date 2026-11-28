"""Small offline direction hypotheses, not an executable path or training."""
from recruitment_screen import *
from scipy.optimize import least_squares
from fast_full_geometry import GeometryCache
from subset_entry_force_check_v2 import check as static_check
from motion_force_check_v1 import check as moving_check
source=json.loads((P/'subset_measured_full_path_v2_preflight.json').read_text())['samples'];grid=json.loads((P/'motion_grid_v1_nodes.json').read_text());base=grid['3,0']['candidate'];nxt=source[11]['candidate'];R=np.array(base['hand_rotation_in_knife']);Rnext=np.array(nxt['hand_rotation_in_knife']);dr=Rotation.from_matrix(Rnext@R.T).as_rotvec();t=np.array(base['hand_root_in_knife_m']);delta=np.array(nxt['hand_root_in_knife_m'])-t;q0=np.array(base['joint_rad']);dy=nxt['joint_rad'][0]-q0[0];K=np.array(base['cutting_pose']);g=GeometryCache();rows=[];required=('thumb','index','middle','pinky')
for rf in [-2.,-1.,0.,.5,1.,2.]:
 for yf in [-2.,-1.,0.,1.,2.]:
  RR=Rotation.from_rotvec(dr*rf).as_matrix()@R;tt=t+delta
  def unpack(z):
   q=q0.copy();q[0]+=dy*yf;q[[1,2,3,5]]=z;return q
  def residual(z):return np.array([1000*(digit_gap(RR,tt,unpack(z),p)[0]-.00005) for p in required])
  fit=least_squares(residual,q0[[1,2,3,5]],bounds=(np.full(4,1e-6),caps[[1,2,3,5]]-1e-6),max_nfev=80,diff_step=1e-4);q=unpack(fit.x);c=dict(base,joint_rad=q.tolist(),hand_rotation_in_knife=RR.tolist(),hand_root_in_knife_m=tt.tolist());X=np.eye(4);X[:3,:3]=RR;X[:3,3]=tt;H=K@X;arm,pe,re=m.hand.kin.solve(H[:3,3]+H[:3,:3]@np.array([0,0,.065]),H[:3,:3],np.array(base['arm_q']));c['arm_q']=arm.tolist();static=static_check(c,required_parts=required)[0];moving=moving_check(dict(base,motion_next=c),required_parts=required)[0];geo=g.check(arm,q,K);loaded=g.check(arm,np.array(static['command']),K) if static['feasible'] else None;ok=bool(max(abs(fit.fun))<.05 and pe<.0003 and re<.003 and abs(arm[5])<=.9 and arm[1]<=1.9 and static['feasible'] and moving['feasible'] and geo['passed'] and loaded and loaded['board_gap_m']>.003 and loaded['blade_gap_m']>.002 and not loaded['self_intersections'] and not loaded['knife_nonhand_intersections']);rows.append(dict(rotation_factor=rf,yaw_factor=yf,passed=ok,static=static,moving=moving,geometry=geo,loaded=loaded,candidate=c));print('DIRECTION',rf,yf,ok,moving['feasible'],flush=True)
r=dict(found=any(x['passed'] for x in rows),samples=rows,scope='Local coarse tangent hypotheses from offline beta.025. Not a validated native route, no full grip/training.');(P/'inward_direction_v1_report.json').write_text(json.dumps(r,indent=2));print('DIRECTION_RESULT',r['found'],flush=True)
