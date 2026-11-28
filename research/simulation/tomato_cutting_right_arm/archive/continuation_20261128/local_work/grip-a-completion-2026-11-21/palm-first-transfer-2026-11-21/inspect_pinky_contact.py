import json,numpy as np
from pxr import UsdPhysics
from scipy.spatial.transform import Rotation
from cooked_model import Model,R
m=Model();bodies=[str(x.GetPath()) for x in m.stage.Traverse() if str(x.GetPath()).startswith('/dual_ar5_o6/') and x.HasAPI(UsdPhysics.RigidBodyAPI) and UsdPhysics.RigidBodyAPI(x).GetRigidBodyEnabledAttr().Get()!=False];ki=bodies.index('/dual_ar5_o6/MountedKnife');rows=[]
for test in ['near_supported_hold_40','near_supported_hold_41']:
 result=json.loads((R/test/'result.json').read_text());last=result['last'];raw=json.loads((R/test/'stop_contact_details.json').read_text());counts=np.array(raw['counts']);starts=np.array(raw['starts']);assert len(bodies)==counts.shape[0];poses=dict(zip(last['body_names'],last['body_poses']));q=np.array(result['samples'][-1]['actual_q'][7:]);H=np.array(last['hand_pose']);hr=Rotation.from_quat(H[3:]).as_matrix();ht=H[:3];links=m.hand.transforms(q);contacts=[]
 for i,body in enumerate(bodies):
  if 'right_rh_pinky' not in body:continue
  name=body.rsplit('/',1)[-1];bp=poses[name];br=Rotation.from_quat(bp[3:]).as_matrix();bt=np.array(bp[:3]);l=links[name]
  for j in range(int(starts[i,ki]),int(starts[i,ki]+counts[i,ki])):
   point=np.array(raw['points'][j]);normal=np.array(raw['normals'][j]);local=br.T@(point-bt);qq=q.copy();qq[5]+=1e-5;ll=m.hand.transforms(qq)[name];v=hr@((ll[:3,:3]@local+ll[:3,3])-(l[:3,:3]@local+l[:3,3]))/1e-5;contacts.append(dict(body=name,force_N=raw['forces'][j],point=point.tolist(),normal=normal.tolist(),normal_motion_per_q_m_rad=float(v@normal)))
 rows.append(dict(test=test,pinky_q=q[-1],pinky_target=result['samples'][-1]['command_target'][-1],contacts=contacts))
(R/'pinky_contact_direction_audit.json').write_text(json.dumps(rows,indent=2));print(json.dumps(rows,indent=2))
