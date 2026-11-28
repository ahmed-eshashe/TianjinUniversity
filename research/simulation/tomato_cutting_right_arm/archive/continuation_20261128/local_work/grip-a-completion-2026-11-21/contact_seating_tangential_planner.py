"""Privileged geometric diagnostic planner; no training or physics changes."""
import numpy as np
from scipy.spatial.transform import Rotation
from scipy.optimize import lsq_linear
from cooked_model import Model
class TangentialContactSeatingPlanner:
 def __init__(self):self.model=Model();self.orientation=None
 @staticmethod
 def matrix(p):
  t=np.eye(4);t[:3,:3]=Rotation.from_quat(p[3:]).as_matrix();t[:3,3]=p[:3];return t
 def step(self,knife_pose,hand_pose,q,normals):
  m=self.model;K=self.matrix(knife_pose);H=self.matrix(hand_pose);T=np.linalg.inv(K)@H;r=T[:3,:3];t=T[:3,3];q=np.array(q);a=m.audit(r,t,q);links=m.hand.transforms(q)
  if self.orientation is None:self.orientation=K[:3,:3].copy()
  palm=a['right_rh_hand_base_link']['handle'];d=np.array(palm['a_m'])-np.array(palm['b_m']);gap=np.linalg.norm(d);v=.002*d/max(gap,1e-8);omega=K[:3,:3].T@(-1.*Rotation.from_matrix(K[:3,:3]@self.orientation.T).as_rotvec());omega=np.clip(omega,-.1,.1);center=np.mean([np.array(a['right_rh_'+p+'_distal']['handle']['b_m']) for p in ['thumb','index','middle','ring','pinky']],axis=0);A=[];b=[]
  for i,part in enumerate(['thumb','index','middle','ring','pinky'],1):
   name='right_rh_'+part+'_distal';d=a[name]['handle'];pt=np.array(d['a_m']);point=np.array(d['b_m']);n=K[:3,:3].T@np.array(normals[i])
   if np.linalg.norm(n)<.5:
    delta=pt-point;n=delta/max(np.linalg.norm(delta),1e-8)
   l=links[name];local=(r@l[:3,:3]).T@(pt-t-r@l[:3,3]);J=[]
   for j in range(6):
    qq=q.copy();qq[j]+=1e-5;ll=m.hand.transforms(qq)[name];p=t+r@(ll[:3,:3]@local+ll[:3,3]);J.append((p-pt)/1e-5)
   J=np.array(J).T;desired=v+np.cross(omega,point-center);A.append(n@J);b.append(n@desired)
   tangent=np.eye(3)-np.outer(n,n);A.extend(.2*tangent@J);b.extend(.2*tangent@desired)
  A=np.array(A);b=np.array(b);sol=lsq_linear(np.r_[A,np.eye(6)*.001],np.r_[b,np.zeros(6)],bounds=(-.05,.05));assert sol.success and np.all(np.isfinite(sol.x))
  return sol.x,dict(palm_gap_m=float(gap),desired_translation_knife_m_s=v.tolist(),desired_angular_knife_rad_s=omega.tolist(),qdot_rad_s=sol.x.tolist(),normal_velocity_residual_m_s=(A@sol.x-b).tolist())
