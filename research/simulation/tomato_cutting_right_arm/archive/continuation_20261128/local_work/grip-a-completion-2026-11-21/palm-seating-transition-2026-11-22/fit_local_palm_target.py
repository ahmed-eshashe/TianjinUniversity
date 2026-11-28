"""Local five-contact target with small wrist freedom and unchanged physical joint limits."""
import json,numpy as np
from scipy.optimize import least_squares
from scipy.spatial.transform import Rotation
from transition_checks import m,R,check_pose,force_check,limits,convex_distance,overlap_radius
from strict_contact_force import force_check_strict
from strict_board_wrench import solve as board_force
start=json.loads((R/'palm_normal_seating_polished.json').read_text())['samples'][1];base=start['candidate'];r0=np.array(base['hand_rotation_in_knife']);t0=np.array(base['hand_root_in_knife_m']);q0=np.array(base['joint_rad']);names=['right_rh_hand_base_link']+['right_rh_'+f+'_distal' for f in ['thumb','index','middle','ring']];rows=[]
def signed(vs):
 d,v,h=min([(convex_distance(v,h)['distance_m'],v,h) for v in vs for h in m.handle],key=lambda z:z[0]);return d-2*overlap_radius(v,h) if d<1e-8 else d
for seed_angle in [-.3,0,.3]:
 def decode(z):return Rotation.from_rotvec(z[:3]/100).as_matrix()@r0,t0+z[3:6]/1000,z[6:]
 def fun(z):
  r,t,q=decode(z);w=m.world(r,t,q);res=[1000*(signed(w[n])-.00005) for n in names];res.extend(1000*min(0,signed(vs)-.00002) for n,vs in w.items() if n not in names);return np.r_[res,.0002*z[:6],.0001*(q-q0),.01*max(0,q[4]-1.58)]
 z0=np.r_[0,np.deg2rad(seed_angle)*100,0,np.zeros(3),q0];lo=np.r_[[-1.]*3,[-1.]*3,np.maximum(limits[:,0]+1e-5,q0-.05)];hi=np.r_[[1.]*3,[1.]*3,np.minimum(limits[:,1]-1e-5,q0+.05)];sol=least_squares(fun,np.clip(z0,lo+1e-8,hi-1e-8),bounds=(lo,hi),diff_step=1e-4,max_nfev=120,ftol=1e-10,xtol=1e-10,gtol=1e-10);r,t,q=decode(sol.x);c=dict(base,hand_rotation_in_knife=r.tolist(),hand_root_in_knife_m=t.tolist(),joint_rad=q.tolist());a=check_pose(c,start['audit']['arm_q']);row=dict(seed_angle_deg=seed_angle,candidate=c,audit=a,wrist_translation_change_m=(t-t0).tolist(),wrist_rotation_change_rad=(sol.x[:3]/100).tolist(),ring_joint_rad=float(q[4]));
 if a['passed']:
  K=np.array(c['cutting_pose']);H=m.hand.kin.transforms(a['arm_q'])[m.hand.kin.hand_path];rel=np.linalg.inv(K)@H;ac=dict(c,hand_rotation_in_knife=rel[:3,:3].tolist(),hand_root_in_knife_m=rel[:3,3].tolist());row['strict_force']=force_check_strict(ac);row['strict_board_force']=board_force(m,ac)
 row['palm_target_passed']=bool(a['passed'] and .00001<a['actual_palm_gap_m']<.0001 and row.get('strict_force',{}).get('feasible') and row.get('strict_board_force',{}).get('feasible'));rows.append(row);print(seed_angle,row['palm_target_passed'],a.get('actual_palm_gap_m'),q[4],flush=True);(R/'local_palm_targets.json').write_text(json.dumps(rows,indent=2))
