"""Offline directional-friction hypothesis, never a simulator material change."""
from wrench_model_mu04 import build as static_build
import numpy as np

def transform(c):
 K=np.array(c['cutting_pose']);X=np.eye(4);X[:3,:3]=c['hand_rotation_in_knife'];X[:3,3]=c['hand_root_in_knife_m'];return K,K@X

def build(m,c,threshold=.00035):
 b=static_build(m,c,threshold);nxt=c.get('motion_next',c);K,H=transform(c);Kn,Hn=transform(nxt);links=m.hand.transforms(np.array(c['joint_rad']));next_links=m.hand.transforms(np.array(nxt['joint_rad']));allowed=np.ones(b['A'].shape[1],dtype=bool);records=[]
 for i,contact in enumerate(b['contacts']):
  name=contact['body'];point=np.r_[contact['point'],1.];world=K@point;T=H@links[name];Tn=Hn@next_links[name];relative=K[:3,:3].T@((Tn@np.linalg.solve(T,world)-Kn@point)[:3]);normal=np.array(contact['normal']);tangent=relative-normal*float(relative@normal);length=np.linalg.norm(tangent)
  if length>1e-8:
   desired=tangent/length;rays=b['A'][:3,i*8:(i+1)*8]+normal[:,None];rays/=np.linalg.norm(rays,axis=0);keep=np.argsort(desired@rays)[-2:];allowed[i*8:(i+1)*8]=False;allowed[i*8+keep]=True
  records.append(dict(part=contact['part'],relative_tangent_step_m=tangent.tolist(),sliding_hypothesis=bool(length>1e-8)))
 b['motion_allowed']=allowed;b['motion_records']=records;return b
