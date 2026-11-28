import json,numpy as np
from scipy.spatial.transform import Rotation,Slerp
from cooked_model import Model,R
class PalmFirstPrefixPreload:
 def __init__(self):
  self.model=Model();p=json.loads((R/'prefix_route_snapshot.json').read_text());self.poses=[p['start']]+[n['candidate'] for n in p['nodes']];self.q=np.array([p['joint_rad'] for p in self.poses]);self.ts=np.array([p['hand_root_in_knife_m'] for p in self.poses]);self.rots=Rotation.from_matrix(np.array([p['hand_rotation_in_knife'] for p in self.poses]));self.slerp=Slerp(np.arange(len(self.poses)),self.rots);self.reference=None;self.elapsed=0.
 def step(self,hand_pose,arm_q,advance=True):
  if self.reference is None:
   H=np.eye(4);H[:3,:3]=Rotation.from_quat(hand_pose[3:]).as_matrix();H[:3,3]=hand_pose[:3];T=np.eye(4);T[:3,:3]=self.rots[0].as_matrix();T[:3,3]=self.ts[0];self.reference=H@np.linalg.inv(T);self.initial_H=H.copy();qref,pe,re=self.model.hand.kin.solve(H[:3,3]+H[:3,:3]@np.array([0,0,.065]),H[:3,:3],arm_q);self.arm_preload=np.array(arm_q)-qref
  if advance:self.elapsed=min(5.,self.elapsed+.05)
  u=self.elapsed/5.;f=(10*u**3-15*u**4+6*u**5)*(len(self.poses)-1);i=min(int(f),len(self.poses)-2);a=f-i;T=np.eye(4);T[:3,:3]=self.slerp(f).as_matrix();T[:3,3]=(1-a)*self.ts[i]+a*self.ts[i+1];H=self.reference@T;dist=float(np.linalg.norm(H[:3,3]-self.initial_H[:3,3]));assert dist<=.04,'Palm advance exceeds 40 mm';q,pe,re=self.model.hand.kin.solve(H[:3,3]+H[:3,:3]@np.array([0,0,.065]),H[:3,:3],arm_q)
  if pe>.0002 or re>.002:raise ValueError(('Palm advance reach failure',pe,re))
  return q+self.arm_preload,(1-a)*self.q[i]+a*self.q[i+1]-self.q[0],dict(prefix_progress=f/(len(self.poses)-1),planned_palm_gap_m=.034775737143775395-.002*f/(len(self.poses)-1),arm_advance_m=dist,arm_position_error_m=pe,arm_rotation_error_rad=re)
