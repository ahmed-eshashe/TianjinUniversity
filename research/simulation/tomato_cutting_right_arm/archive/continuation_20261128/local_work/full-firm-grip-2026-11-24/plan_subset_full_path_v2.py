"""Offline candidate continuation: modest relative-hand seating plus two degrees of roll."""
from recruitment_screen import *
from scipy.optimize import least_squares, brentq
from scipy.spatial.transform import Slerp
from fast_full_geometry import GeometryCache
from subset_entry_force_check_v2 import check as subset_check
def check(c):return subset_check(c,required_parts=('thumb','index','middle','pinky'))
caps=caps.copy();caps[2:4]=1.43

def plan(state,actor_ids,authored_knife_reference=None,beta_end=.05,roll_degrees=2.):
 actualK0=mat(state['knife_pose']);H0=mat(state['hand_pose']);X0=np.linalg.inv(actualK0)@H0;K0=actualK0.copy() if authored_knife_reference is None else np.array(authored_knife_reference).copy();end=json.loads((P/'lower_curl_yaw094_margin_audit.json').read_text())['candidate'];endK=np.array(end['cutting_pose']);mid=json.loads((P/'lowercurl_midpath_repair_v2_audit.json').read_text())['candidate'];rs=Slerp([0,.35,1],Rotation.from_matrix([X0[:3,:3],mid['hand_rotation_in_knife'],end['hand_rotation_in_knife']]));ks=Slerp([0,1],Rotation.from_matrix([K0[:3,:3],endK[:3,:3]]));total=float(Rotation.from_matrix(K0[:3,:3].T@endK[:3,:3]).magnitude());q0=np.array(state['q'])[actor_ids[7:]];q=q0.copy();seed=np.array(state['q'])[actor_ids[:7]];verts=np.concatenate(m.handle+m.blade);g=GeometryCache();rows=[];previous_palm_normal=None
 for u in np.linspace(0,1,259):
  beta=beta_end*u;alpha=np.deg2rad(roll_degrees)/total*np.sqrt(u);R=Rotation.from_rotvec([0.,0.,0. if beta<=.35 else -.08*np.sin(np.pi*(beta-.35)/.65)/np.sin(np.pi*.2/.65)]).as_matrix()@rs(beta).as_matrix();t=np.array([np.interp(beta,[0,.35,1],[X0[j,3],mid['hand_root_in_knife_m'][j],end['hand_root_in_knife_m'][j]]) for j in range(3)]);yaw=float(np.interp(beta,[0,.35,.525,1],[q0[0],mid['joint_rad'][0],.94,end['joint_rad'][0]]));prior=q.copy()
  def palm_info(tt):
   vv=m.world(R,tt,q)['right_rh_hand_base_link'];items=[(convex_distance(v,h),v,h) for v in vv for h in m.handle];d,v,h=min(items,key=lambda x:x[0]['distance_m']);gap=d['distance_m']-2*overlap_radius(v,h);normal=np.array(d['a_m'])-np.array(d['b_m']);length=np.linalg.norm(normal);return gap,normal/length if length>1e-7 else None
  palm_distance,palm_normal=palm_info(t)
  if palm_distance<.00005:
   assert previous_palm_normal is not None,'No valid incoming palm normal';normal=previous_palm_normal.copy();t_nominal=t.copy()
   def distance_at(delta):return palm_info(t_nominal+normal*delta)[0]-.00005
   assert distance_at(.02)>0,'Palm clearance correction has no bracket';delta=brentq(distance_at,0.,.02,xtol=1e-12);t=t_nominal+normal*delta;palm_distance,palm_normal=palm_info(t)
  if palm_normal is not None:previous_palm_normal=palm_normal
  def unpack(z):
   zz=q0.copy();zz[0]=yaw;zz[[1,2,3,5]]=z;return zz
  def fun(z):return np.r_[[1000*(digit_gap(R,t,unpack(z),d)[0]-.00005) for d in ['thumb','index','middle','pinky']],.001*(z-prior[[1,2,3,5]])]
  fit=least_squares(fun,np.clip(q[[1,2,3,5]],1e-6,caps[[1,2,3,5]]-1e-6),bounds=(np.zeros(4)+1e-6,caps[[1,2,3,5]]-1e-6),max_nfev=80,diff_step=1e-4);q=unpack(fit.x);K=K0.copy();K[:3,:3]=ks(alpha).as_matrix()
  if u:K[2,3]=board-min((verts@K[:3,:3].T)[:,2])
  X=np.eye(4);X[:3,:3]=R;X[:3,3]=t;H=K@X;seed,pe,re=m.hand.kin.solve(H[:3,3]+H[:3,:3]@np.array([0,0,.065]),H[:3,:3],seed);c=dict(joint_rad=q.tolist(),arm_q=seed.tolist(),hand_rotation_in_knife=R.tolist(),hand_root_in_knife_m=t.tolist(),cutting_pose=K.tolist());force=check(c)[0];geo=g.check(seed,q,K);loaded=g.check(seed,np.array(force['command']),K) if force['feasible'] else None;ok=bool(force['opposition']<-.5 and max(abs(fun(fit.x)[:4]))<.05 and pe<.0003 and re<.003 and abs(seed[5])<=.9 and seed[1]<=1.9 and geo['passed'] and all(ct['part']!='ring' for ct in force['contacts']) and loaded and not loaded['self_intersections'] and not loaded['knife_nonhand_intersections'] and loaded['board_gap_m']>.003 and loaded['blade_gap_m']>.002 and np.all(np.array(force['command'])<=np.r_[caps[:2],np.minimum(1.45,q[2:4]+.1),caps[4:]]) and force['command'][4]-q[4]<=.028+1e-10);rows.append(dict(degrees=float(roll_degrees*np.sqrt(u)),contact_q=q.tolist(),u=float(u),beta=float(beta),additional_roll_deg=float(roll_degrees*np.sqrt(u)),passed=ok,candidate=c,hand_world=H.tolist(),force=force,geometry=geo,loaded=loaded,palm_gap_m=m.audit(R,t,q)['right_rh_hand_base_link']['handle']['distance_m']));print('AFTER_ROLL_PLAN',u,ok,force['feasible'],flush=True)
  if not ok:break
 return dict(passed=len(rows)==259 and all(r['passed'] for r in rows),samples=rows,authored_start_knife_reference=K0.tolist(),measured_start_knife_pose=state['knife_pose'],scope='Fresh measured relative hand geometry; fixed authored knife reference preserved. Offline planning only; native qualification required')
