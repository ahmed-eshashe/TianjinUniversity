import json,numpy as np
from scipy.spatial.transform import Rotation
from cooked_model import Model,R
m=Model();rows=json.loads((R/'near_supported_wrap_candidates.json').read_text())
for row in rows:
 if 'arm_rad' not in row:continue
 p=row['candidate'];K=np.array(p['cutting_pose']);K[2,3]+=.08;p['cutting_pose']=K.tolist();rot=K[:3,:3]@np.array(p['hand_rotation_in_knife']);root=K[:3,:3]@np.array(p['hand_root_in_knife_m'])+K[:3,3];arm,pe,re=m.hand.kin.solve(root+rot@np.array([0,0,.065]),rot,np.array(row['arm_rad']));row.update(arm_rad=arm.tolist(),position_error_m=pe,center_error_m=pe,rotation_error_rad=re,knife_pose_xyzw=np.r_[K[:3,3],Rotation.from_matrix(K[:3,:3]).as_quat()].tolist())
(R/'near_supported_elevated_candidates.json').write_text(json.dumps(rows,indent=2))
