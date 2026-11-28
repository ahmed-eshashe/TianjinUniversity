"""Privileged geometric diagnostic planner; no training or physics changes."""
import numpy as np
import json
from scipy.spatial.transform import Rotation
from scipy.optimize import lsq_linear
from cooked_model import Model,R
class FullPoseSeatingPlanner:
 def __init__(self):
  self.model=Model();self.orientation=None;self.start_center=None
  goal=json.loads((R/'route_clear_candidate.json').read_text());r=np.array(goal['hand_rotation_in_knife']);t=np.array(goal['hand_root_in_knife_m']);self.goal_rotation=r.T;self.hc=(self.model.handle[0].min(0)+self.model.handle[0].max(0))/2;self.goal_center=r.T@(self.hc-t)
 @staticmethod
 def matrix(p):
  t=np.eye(4);t[:3,:3]=Rotation.from_quat(p[3:]).as_matrix();t[:3,3]=p[:3];return t
 def step(self,knife_pose,hand_pose,q,normals):
  m=self.model;K=self.matrix(knife_pose);H=self.matrix(hand_pose);T=np.linalg.inv(K)@H;r=T[:3,:3];t=T[:3,3];q=np.array(q);a=m.audit(r,t,q);links=m.hand.transforms(q)
  relative=np.linalg.inv(H)@K;current_center=relative[:3,:3]@self.hc+relative[:3,3]
  if self.orientation is None:self.orientation=relative[:3,:3].copy();self.start_center=current_center.copy()
  delta=self.goal_center-current_center;distance=float(np.linalg.norm(delta));initial_delta=self.goal_center-self.start_center;progress=float(np.clip((current_center-self.start_center)@initial_delta/max(initial_delta@initial_delta,1e-12),0,1));rotation_path=Rotation.from_matrix(self.goal_rotation@self.orientation.T).as_rotvec();desired_rotation=Rotation.from_rotvec(progress*rotation_path).as_matrix()@self.orientation
  v=K[:3,:3].T@H[:3,:3]@(min(.002,.5*distance)*delta/max(distance,1e-8));error=Rotation.from_matrix((H[:3,:3]@desired_rotation)@K[:3,:3].T).as_rotvec();omega_world=.4*error;omega_world*=min(1.,.08/max(np.linalg.norm(omega_world),1e-9));omega=K[:3,:3].T@omega_world
  gap=a['right_rh_hand_base_link']['handle']['distance_m'];center=self.hc;A=[];b=[]
  for i,part in enumerate(['thumb','index','middle','ring','pinky'],1):
   name='right_rh_'+part+'_distal';d=a[name]['handle'];pt=np.array(d['a_m']);point=np.array(d['b_m']);n=K[:3,:3].T@np.array(normals[i])
   if np.linalg.norm(n)<.5:
    delta=pt-point;n=delta/max(np.linalg.norm(delta),1e-8)
   l=links[name];local=(r@l[:3,:3]).T@(pt-t-r@l[:3,3]);J=[]
   for j in range(6):
    qq=q.copy();qq[j]+=1e-5;ll=m.hand.transforms(qq)[name];p=t+r@(ll[:3,:3]@local+ll[:3,3]);J.append((p-pt)/1e-5)
   J=np.array(J).T;A.append(n@J);b.append(n@(v+np.cross(omega,point-center)))
  A=np.array(A);b=np.array(b);sol=lsq_linear(np.r_[A,np.eye(6)*.001],np.r_[b,np.zeros(6)],bounds=(-.05,.05));assert sol.success and np.all(np.isfinite(sol.x))
  return sol.x,dict(goal_distance_m=distance,path_progress=progress,orientation_tracking_error_rad=float(np.linalg.norm(error)),palm_gap_m=float(gap),desired_translation_knife_m_s=v.tolist(),desired_angular_knife_rad_s=omega.tolist(),qdot_rad_s=sol.x.tolist(),normal_velocity_residual_m_s=(A@sol.x-b).tolist())
