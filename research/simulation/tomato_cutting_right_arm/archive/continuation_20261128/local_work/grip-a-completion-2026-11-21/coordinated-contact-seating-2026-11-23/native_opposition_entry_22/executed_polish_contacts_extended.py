"""Bracketed single-joint correction to the same 50 micrometre contact target."""
import numpy as np
from scipy.optimize import brentq
from transition_checks import m,limits,convex_distance,overlap_radius

def polish(c):
 q=np.array(c['joint_rad']);r=np.array(c['hand_rotation_in_knife']);t=np.array(c['hand_root_in_knife_m']);records=[]
 for name,j in [('thumb',1),('index',2),('middle',3),('ring',4)]:
  body='right_rh_'+name+'_distal';start=float(q[j])
  def error(value):
   qq=q.copy();qq[j]=value;vs=m.world(r,t,qq)[body];d,v,h=min([(convex_distance(v,h)['distance_m'],v,h) for v in vs for h in m.handle],key=lambda z:z[0]);signed=d-2*overlap_radius(v,h) if d<1e-8 else d;return signed-.00005
  before=error(start)
  if abs(before)<.000005:continue
  roots=[]
  for radius in [.02,.04,.08]:
   points=np.unique(np.clip(start+np.linspace(-radius,radius,17),limits[j,0]+1e-5,limits[j,1]-1e-5));values=[error(v) for v in points]
   for a,b,fa,fb in zip(points,points[1:],values,values[1:]):
    if fa*fb<0:roots.append(brentq(error,a,b,xtol=1e-11))
   if roots:break
  if roots:q[j]=min(roots,key=lambda x:abs(x-start))
  records.append(dict(part=name,before_target_error_m=float(before),joint_delta_rad=float(q[j]-start),after_target_error_m=float(error(q[j])),root_found=bool(roots)))
 return dict(c,joint_rad=q.tolist()),records
