from pathlib import Path
import sys,json
import numpy as np
from scipy.spatial.transform import Rotation as Rot
from pxr import Usd
R=Path(__file__).resolve().parent;sys.path[:0]=['/home/omen/teamwork_projects/tomato_cutting_right_arm/rl','/home/omen/teamwork_projects/tomato_cutting_right_arm/scripts']
from plan_contact_seating import HandGeometry
from reach_kinematics import PALM_OFFSET
base=json.loads((R/'endpoint_baseline.json').read_text());path=json.loads((R/'anchor_path_attempt.json').read_text());review=json.loads((R.parent/'grip-feasibility-review-2026-11-18/candidate_review.json').read_text())['candidates'][0];m=HandGeometry(Usd.Stage.Open('/home/omen/Documents/Codex/experiments/vision_knife_pickup_guarded_approach_20261115_v52/medium_original_handle_v01.usda'));r0=np.array(review['hand_rotation_in_knife']);pose=base['knife_pose_xyzw'];kr=Rot.from_quat(pose[3:]).as_matrix();pos=np.array(pose[:3]);seed=np.array(base['arm_rad']);offset=np.array(base['command_target'])[7:]-base['joint_rad'];commands=[base['command_target']];errors=[];accepted=[]
for row in path['rows']:
 if row['anchor_error_m']>.0005 or row['handle_gap_bound_violation_m']>.0001 or row['minimum_blade_gap_bound_m']<.0019 or row['target_translation_error_m']>.005:break
 x=np.array(row['x']);rr=Rot.from_rotvec(x[3:6]).as_matrix()@r0;arm,pe,re=m.kin.solve(pos+kr@(x[:3]+rr@PALM_OFFSET),kr@rr,seed)
 assert pe<.0002 and re<.002
 commands.append(np.r_[arm,x[6:]+offset].tolist());seed=arm;errors.append([pe,re]);accepted.append(row)
assert len(accepted)>0
base.update(route_commands=commands,route_duration_s=5.,settle_s=1.,hold_s=3.,accepted_fraction=accepted[-1]['fraction'],ik_errors=errors,scope='Restored baseline followed by screened partial contact-preserving motion. Not a full regrasp; no object pose writes after reset.')
(R/'endpoint_prefix.json').write_text(json.dumps(base,indent=2));print('accepted fraction',base['accepted_fraction'],'waypoints',len(commands))
