"""Refit finger joints at an interpolated hand/knife pose. No native execution."""
import numpy as np
from scipy.optimize import least_squares
from scipy.spatial.transform import Rotation,Slerp
from transition_checks import m,check_pose,limits,convex_distance,overlap_radius
from board_supported_wrench import solve as board_force
from thumb_redundancy import recover
from polish_contacts import polish
names=['right_rh_'+f+'_distal' for f in ['thumb','index','middle','ring']]
def signed(vs):
 d,v,h=min([(convex_distance(v,h)['distance_m'],v,h) for v in vs for h in m.handle],key=lambda z:z[0]);return d-2*overlap_radius(v,h) if d<1e-8 else d

def interpolate(a,b,f,seed,refit=True):
 r=Slerp([0,1],Rotation.from_matrix([a['hand_rotation_in_knife'],b['hand_rotation_in_knife']]))(f).as_matrix();t=(1-f)*np.array(a['hand_root_in_knife_m'])+f*np.array(b['hand_root_in_knife_m']);q0=(1-f)*np.array(a['joint_rad'])+f*np.array(b['joint_rad']);K=(1-f)*np.array(a['cutting_pose'])+f*np.array(b['cutting_pose']);K[:3,:3]=Slerp([0,1],Rotation.from_matrix([np.array(a['cutting_pose'])[:3,:3],np.array(b['cutting_pose'])[:3,:3]]))(f).as_matrix();K[2,3]=-min((np.concatenate(m.handle+m.blade)@K[:3,:3].T)[:,2]);q=q0.copy()
 if refit:
  def fun(qq):
   w=m.world(r,t,qq);res=[1000*(signed(w[n])-.00005) for n in names];res.extend(1000*min(0,signed(vs)-.00002) for n,vs in w.items() if n not in names);return np.r_[res,.0001*(qq-q0)]
  sol=least_squares(fun,q0,bounds=(limits[:,0]+1e-5,limits[:,1]-1e-5),diff_step=1e-4,max_nfev=60,ftol=1e-10,xtol=1e-10,gtol=1e-10);q=sol.x
 c=dict(hand_rotation_in_knife=r.tolist(),hand_root_in_knife_m=t.tolist(),joint_rad=q.tolist(),cutting_pose=K.tolist());c,polishes=polish(c);audit=check_pose(c,seed);recovery=[]
 if not audit['passed'] and audit.get('actual_hand_geometry_passed') and not audit.get('force',{}).get('feasible'):
  cc,aa,recovery=recover(c,audit['arm_q'])
  if cc is not None:c=cc;audit=aa
 board=None
 if audit['passed']:
  H=m.hand.kin.transforms(audit['arm_q'])[m.hand.kin.hand_path];rel=np.linalg.inv(K)@H;actual=dict(c,hand_rotation_in_knife=rel[:3,:3].tolist(),hand_root_in_knife_m=rel[:3,3].tolist());board=board_force(m,actual)
 return dict(segment_fraction=f,contact_polishes=polishes,candidate=c,audit=audit,board_force=board,thumb_recovery_trials=recovery,max_joint_refit_rad=float(max(abs(np.array(c['joint_rad'])-q0))),passed=bool(audit['passed'] and board and board['feasible']))
