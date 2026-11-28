"""Contact-preserving thumb yaw/pitch search under unchanged force/geometry gates."""
import numpy as np
from scipy.optimize import least_squares
from transition_checks import m,check_pose,limits,convex_distance,overlap_radius

from strict_contact_force import force_check_strict as force_check

def recover(base,seed):
 q0=np.array(base['joint_rad']);r=np.array(base['hand_rotation_in_knife']);t=np.array(base['hand_root_in_knife_m']);trials=[]
 def signed(vs):
  d,v,h=min([(convex_distance(v,h)['distance_m'],v,h) for v in vs for h in m.handle],key=lambda z:z[0]);return d-2*overlap_radius(v,h) if d<1e-8 else d
 for delta in [.025,.05,.075,.1,.15,-.025,-.05,-.1]:
  q=q0.copy();q[0]=np.clip(q0[0]+delta,limits[0,0]+1e-5,limits[0,1]-1e-5)
  def fun(x):
   qq=q.copy();qq[1]=x[0];w=m.world(r,t,qq);res=[1000*(signed(w['right_rh_thumb_distal'])-.00005)];res.extend(1000*min(0,signed(vs)-.00002) for n,vs in w.items() if 'thumb' in n and not n.endswith('distal'));return np.r_[res,.0001*(x[0]-q0[1])]
  sol=least_squares(fun,[q0[1]],bounds=([limits[1,0]+1e-5],[limits[1,1]-1e-5]),diff_step=1e-4,max_nfev=80,ftol=1e-10,xtol=1e-10,gtol=1e-10);q[1]=sol.x[0];c=dict(base,joint_rad=q.tolist());g=m.audit(r,t,q);geo=bool(.00001<g['right_rh_thumb_distal']['handle']['distance_m']<.0001 and max(x['handle_overlap_radius_m'] for x in g.values())<1e-6 and min(x['blade_gap_m'] for x in g.values())>.002);row=dict(delta_yaw_rad=delta,geometry_passed=geo)
  if geo:
   row['force']=force_check(c)
   if row['force']['feasible']:
    row['full_audit']=check_pose(c,seed,check_force=False)
    if row['full_audit']['passed']:
     trials.append(row);return c,row['full_audit'],trials
  trials.append(row)
 return None,None,trials
