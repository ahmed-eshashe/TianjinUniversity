"""Read-only virtual ring-target path check. Handle contact is intended."""
import numpy as np
from scipy.spatial.transform import Rotation
from cooked_model import Model,convex_distance,overlap_radius
class PreloadGeometry:
 def check(self,state,hand_q,target_floor,board_z):
  m=Model();q=np.array(hand_q);T=np.linalg.inv(state['relative_tool']);rr=T[:3,:3];tt=T[:3,3];kr=Rotation.from_quat(state['knife_pose'][3:]).as_matrix();kp=np.array(state['knife_pose'][:3]);limits=m.hand.kin.limits['right_rh_ring_mcp_pitch'];rows=[]
  for value in np.linspace(q[4],target_floor,33):
   qq=q.copy();qq[4]=value;world=m.world(rr,tt,qq);moving={n:vs for n,vs in world.items() if 'ring' in n};blade=min(convex_distance(v,h)['distance_m'] for vs in moving.values() for v in vs for h in m.blade);bad=[]
   for n,vs in moving.items():
    for other,ovs in world.items():
     if 'ring' in other or other=='right_rh_hand_base_link':continue
     ov=max(overlap_radius(a,b) for a in vs for b in ovs)
     if ov>1e-6:bad.append(dict(a=n,b=other,overlap_m=ov))
   boardgap=min(float((v@kr.T+kp)[:,2].min()-board_z) for vs in moving.values() for v in vs);rows.append(dict(q=float(value),blade_gap_m=blade,board_gap_m=boardgap,cross_digit_intersections=bad,passed=bool(blade>.002 and boardgap>.003 and not bad and limits[0]<value<limits[1])))
  return dict(scope='Sampled virtual ring-target path from live grip. Intended handle contact allowed; no dynamics or force proof.',target_floor_rad=float(target_floor),physical_joint_limits_rad=limits.tolist(),samples=rows,passed=all(x['passed'] for x in rows))
