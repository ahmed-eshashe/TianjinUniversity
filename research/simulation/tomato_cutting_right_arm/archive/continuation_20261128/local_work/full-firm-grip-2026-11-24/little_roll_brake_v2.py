"""Bounded goal reduction for overshoot; no change to force/physics safety limits."""
import numpy as np
from scipy.spatial.transform import Rotation

def adjust(requested,expectedK,actualK,axis_world,contacts,com_local,previous_integral=0.,dt=.05):
 goals=np.array(requested,dtype=float).copy();E=np.array(expectedK);A=np.array(actualK);axis=np.array(axis_world);assert abs(np.linalg.norm(axis)-1.)<1e-9
 error=float(Rotation.from_matrix(E[:3,:3]@A[:3,:3].T).as_rotvec()@axis);com=A[:3,:3]@np.array(com_local)+A[:3,3];found=[x for x in contacts if x['part']=='pinky' and x['force_N']>0];load=sum(x['force_N'] for x in found);lever=sum(x['force_N']*float(np.cross(np.array(x['point'])-com,-np.array(x['normal']))@axis) for x in found)/load if load>0 else 0.;delta=0.
 integral=float(previous_integral);assert -.300000001<=integral<=0.
 if lever>.002:
  dead=np.deg2rad(.05);dead_error=min(error+dead,0.)+max(error-dead,0.);integral=float(np.clip(integral+np.clip(10.*dead_error*dt,-.05*dt,.05*dt),-.3,0.));delta=max(-.3,40.*min(error+dead,0.)+integral)
 assert abs(integral-previous_integral)<=.05*dt+1e-12
 goals[5]=max(min(1.1,goals[5]),goals[5]+delta) if delta<0 else goals[5];applied=float(goals[5]-requested[5]);assert -.3000000001<=applied<=1e-12 and np.all(goals<=np.array([4,8,4,4,4,4])) and np.all(goals[[1,2,3,5]]>.3)
 return goals,dict(integral_N=integral,integral_rate_cap_N_s=.05,roll_error_rad=error,little_normal_moment_arm_m=lever,little_goal_delta_N=applied,maximum_reduction_N=.3,operating_floor_N=1.1,scope='Bounded PI orientation-overshoot force-goal adjustment only; unchanged existing goal slew and physical guards apply.')
