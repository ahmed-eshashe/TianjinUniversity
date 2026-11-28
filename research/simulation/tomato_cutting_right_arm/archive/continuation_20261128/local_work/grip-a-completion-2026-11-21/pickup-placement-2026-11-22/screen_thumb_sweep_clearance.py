import json,numpy as np
from scipy.spatial.transform import Rotation
from cooked_model import Model,R,W
m=Model();c=json.loads((R/'placement_route_audit.json').read_text())['candidate'];rr=np.array(c['hand_rotation_in_knife']);t=np.array(c['hand_root_in_knife_m']);K=np.eye(4);K[:3,:3]=Rotation.from_quat(c['knife_pose'][3:]).as_matrix();K[:3,3]=c['knife_pose'][:3];board=json.loads((W/'scene_config.json').read_text())['board_world_bounds'][1][2];rows=[]
for delta in [0,.01,.015,.02,.025,.03,.035,.04,.05]:
 vals=[];q=np.array(c['closed_q']);q[0]+=delta
 for pitch in np.linspace(.015,.30,101):
  q[1]=pitch;vs=[v for n,vs in m.world(rr,t,q).items() if 'thumb' in n for v in vs];vals.append(min(float((v@K[:3,:3].T+K[:3,3])[:,2].min()-board) for v in vs))
 rows.append(dict(yaw_delta_rad=delta,minimum_thumb_board_gap_m=min(vals)));print(rows[-1])
(R/'thumb_sweep_clearance.json').write_text(json.dumps(rows,indent=2))
