"""Keep the thumb's established contact-face orientation while seating.
Experimental motion only; baseline physics and all guards are unchanged.
"""
import numpy as np
from scipy.optimize import lsq_linear
from full_pose_seating_planner import FullPoseSeatingPlanner
class ThumbNormalAlignmentPlanner(FullPoseSeatingPlanner):
 def __init__(self):
  super().__init__();self.pad_normal=None;self.knife_normal=None
 def step(self,knife_pose,hand_pose,q,normals):
  velocity,info=super().step(knife_pose,hand_pose,q,normals)
  K=self.matrix(knife_pose);H=self.matrix(hand_pose);r=K[:3,:3].T@H[:3,:3];q=np.array(q);body='right_rh_thumb_distal';L=self.model.hand.transforms(q)[body]
  if self.pad_normal is None:
   world=np.array(normals[1]);assert np.linalg.norm(world)>.9
   self.pad_normal=L[:3,:3].T@H[:3,:3].T@world;self.knife_normal=K[:3,:3].T@world
  current=r@L[:3,:3]@self.pad_normal;J=[]
  for j in range(2):
   qq=q.copy();qq[j]+=1e-5;ll=self.model.hand.transforms(qq)[body];J.append((r@ll[:3,:3]@self.pad_normal-current)/1e-5)
  J=np.array(J).T;sol=lsq_linear(np.r_[J,.001*np.eye(2)],np.r_[4.*(self.knife_normal-current),[0.,0.]],bounds=(-.03,.03));assert sol.success
  original=velocity[:2].copy();velocity[:2]=sol.x
  info.update(original_thumb_qdot_rad_s=original.tolist(),qdot_rad_s=velocity.tolist(),thumb_alignment_error_rad=float(np.arccos(np.clip(current@self.knife_normal,-1,1))),thumb_normal_in_knife=current.tolist(),thumb_reference_normal_in_knife=self.knife_normal.tolist())
  return velocity,info
