"""Sub-millimetre wrist translation refit for an unsafe interpolation chord."""
import numpy as np
from scipy.optimize import least_squares
from transition_checks import m,limits,convex_distance,overlap_radius
from polish_contacts import polish
names=['right_rh_'+f+'_distal' for f in ['thumb','index','middle','ring']]
def refine(c,normal_hint=None):
 r=np.array(c['hand_rotation_in_knife']);t0=np.array(c['hand_root_in_knife_m']);q0=np.array(c['joint_rad']);K=np.array(c['cutting_pose'])
 def signed(vs):
  d,v,h=min([(convex_distance(v,h)['distance_m'],v,h) for v in vs for h in m.handle],key=lambda z:z[0]);return d-2*overlap_radius(v,h) if d<1e-8 else d
 def fun(z):
  t=t0+z[:3]/1000;q=z[3:];w=m.world(r,t,q);res=[1000*(signed(w[n])-.00005) for n in names];res.extend(1000*min(0,signed(vs)-.00005) for n,vs in w.items() if n not in names);res.extend(1000*max(0,.0012-min((v@K[:3,:3].T+K[:3,3])[:,2].min() for v in vs)) for vs in w.values());return np.r_[res,.0005*z[:3],.0001*(q-q0)]
 lo=np.r_[[-.25]*3,np.maximum(limits[:,0]+1e-5,q0-.05)];hi=np.r_[[.25]*3,np.minimum(limits[:,1]-1e-5,q0+.05)];initial_shift=np.zeros(3) if normal_hint is None else .2*np.array(normal_hint);sol=least_squares(fun,np.r_[initial_shift,np.clip(q0,lo[3:]+1e-9,hi[3:]-1e-9)],bounds=(lo,hi),diff_step=1e-4,max_nfev=80,ftol=1e-10,xtol=1e-10,gtol=1e-10);cc=dict(c,hand_root_in_knife_m=(t0+sol.x[:3]/1000).tolist(),joint_rad=sol.x[3:].tolist());cc,polishes=polish(cc);return cc,dict(translation_change_m=(sol.x[:3]/1000).tolist(),contact_polishes=polishes)
