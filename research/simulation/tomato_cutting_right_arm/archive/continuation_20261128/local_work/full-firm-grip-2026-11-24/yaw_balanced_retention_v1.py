"""Flat-board retention goals: pair the existing thumb boost with opposing yaw torque."""
import numpy as np

def balance(base,boosted,reported_extra,actualK,contacts,com_local):
 base=np.array(base,dtype=float);boosted=np.array(boosted,dtype=float);A=np.array(actualK);com=A[:3,:3]@np.array(com_local)+A[:3,3]
 def lever(part):
  cs=[c for c in contacts if c['part']==part and c['force_N']>0];load=sum(c['force_N'] for c in cs)
  return sum(c['force_N']*np.cross(np.array(c['point'])-com,-np.array(c['normal']))[2] for c in cs)/load if load>0 else 0.
 lt=float(lever('thumb'));lp=float(lever('pinky'));extra=float(boosted[1]-base[1]);assert -.000000001<=extra<=.500000001 and 0<=reported_extra<=.500000001;extra=max(extra,0.);pinky=0.
 if abs(lt)>1e-6:
  if lt*lp<0 and abs(lp)>.005:
   capacity=min(.25,max(0.,4.-base[5]));extra=min(extra,capacity*abs(lp/lt));pinky=-extra*lt/lp
  else:extra=0.
 goal=base.copy();goal[1]+=extra;goal[5]+=pinky;residual=lt*extra+lp*pinky;assert abs(residual)<1e-6 and 0<=pinky<=.250000001 and np.all(goal<=np.array([4,8,4,4,4,4])) and np.all(goal[[1,2,3,5]]>.3)
 return goal,extra,dict(thumb_yaw_moment_arm_m=lt,little_yaw_moment_arm_m=lp,thumb_extra_N=extra,little_extra_N=pinky,requested_yaw_torque_increment_Nm=residual,base_requested_N=base.tolist(),balanced_requested_N=goal.tolist(),scope='Planned normal-force yaw compensation on the flat board; not a claim that native friction or total torque is zero.')
