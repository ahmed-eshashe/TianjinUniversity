"""Read-only cooked-geometry screen for one previously unloaded finger."""
import numpy as np
from scipy.spatial.transform import Rotation
from scipy.optimize import brentq
from cooked_model import Model,convex_distance,overlap_radius
class RecruitmentPlanner:
 def __init__(self):self.model=Model()
 @staticmethod
 def matrix(p):
  t=np.eye(4);t[:3,:3]=Rotation.from_quat(p[3:]).as_matrix();t[:3,3]=p[:3];return t
 def plan(self,state,hand_q,finger='pinky'):
  m=self.model;q=np.array(hand_q);j={'ring':4,'pinky':5}[finger];T=np.linalg.inv(self.matrix(state['knife_pose']))@self.matrix(state['hand_pose']);r=T[:3,:3];t=T[:3,3];name='right_rh_'+finger+'_distal'
  def gap(v):
   qq=q.copy();qq[j]=v;return min(convex_distance(a,b)['distance_m'] for a in m.world(r,t,qq)[name] for b in m.handle)
  grid=np.linspace(q[j],.6,100);hit=next((i for i,x in enumerate(grid) if gap(x)<.00005),None)
  if hit is None or hit==0:raise ValueError(('No clear opening recruitment path',finger,hit))
  end=brentq(lambda v:gap(v)-.00005,grid[hit],grid[hit-1],xtol=1e-10);checks=[]
  for v in np.linspace(q[j],end,25):
   qq=q.copy();qq[j]=v;world=m.world(r,t,qq);moving={n:vs for n,vs in world.items() if finger in n};blade=min(convex_distance(a,b)['distance_m'] for vs in moving.values() for a in vs for b in m.blade);bad=[]
   for n,vs in moving.items():
    for other,ovs in world.items():
     if finger in other or other=='right_rh_hand_base_link':continue
     ov=max(overlap_radius(a,b) for a in vs for b in ovs)
     if ov>1e-6:bad.append(dict(a=n,b=other,overlap_m=ov))
   checks.append(dict(q=float(v),blade_gap_m=blade,intersections=bad))
  if min(c['blade_gap_m'] for c in checks)<.002 or any(c['intersections'] for c in checks):raise ValueError(('Recruitment geometry gate failed',checks))
  return dict(finger=finger,joint_index=j,start_q=float(q[j]),contact_q=float(end),minimum_target_q=float(end-.02),checks=checks,scope='Sampled live-state moving-finger geometry. Existing thumb/index/middle targets are unchanged by this planner; original pickup controller remains active.')
