from pathlib import Path
import sys,json
import numpy as np
from scipy.spatial.transform import Rotation as Rot
from pxr import Usd
R=Path(__file__).resolve().parent;S=Path('/home/omen/teamwork_projects/tomato_cutting_right_arm');sys.path[:0]=[str(S/'rl'),str(S/'scripts')]
from plan_contact_seating import HandGeometry
from reach_kinematics import PALM_OFFSET
p=json.loads((R/'polished_candidate.json').read_text());old=json.loads((R.parent/'grip-feasibility-review-2026-11-18/candidate_review.json').read_text());a=next(c for c in old['candidates'] if c['id']=='A')
m=HandGeometry(Usd.Stage.Open('/home/omen/Documents/Codex/experiments/vision_knife_pickup_guarded_approach_20261115_v52/medium_original_handle_v01.usda'))
K=np.array(p['cutting_pose']);r=np.array(p['hand_rotation_in_knife']);t=np.array(p['hand_root_in_knife_m']);q=np.array(p['joint_rad']);wr=K[:3,:3]@r;wt=K[:3,:3]@t+K[:3,3];arm,pe,re=m.kin.solve(wt+wr@PALM_OFFSET,wr,a['endpoint_arm_rad'])
g=p['geometry'];limits=np.deg2rad(old['effective_limits_deg']);gate=bool(pe<.0002 and re<.002 and np.all(q>=limits[:,0]) and np.all(q<=limits[:,1]) and not p['cross_digit_intersections'] and max(c['overlap_radius_m'] for c in g.values())<1e-6 and min(c['blade_distance']['distance_m'] for c in g.values())>.002)
e={'geometry_gate_pass':gate,'arm_rad':arm.tolist(),'joint_rad':q.tolist(),'knife_pose_xyzw':np.r_[K[:3,3],Rot.from_matrix(K[:3,:3]).as_quat()].tolist(),'position_error_m':pe,'rotation_error_rad':re,'scope':'Initialized endpoint, knife pose written only at reset. Does not validate path.'}
(R/'endpoint.json').write_text(json.dumps(e,indent=2));print(e)
