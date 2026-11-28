import json,numpy as np
from scipy.spatial.transform import Rotation
from cooked_model import Model,R,PALM_OFFSET
m=Model();p=json.loads((R/'route_terminal_candidate.json').read_text());w=json.loads((R/'route_terminal_wrench_supported.json').read_text())['cases'][0];old=json.loads((R/'endpoint.json').read_text());K=np.array(p['cutting_pose']);K[1,3]+=.05;K[0,3]+=.1;r=np.array(p['hand_rotation_in_knife']);t=np.array(p['hand_root_in_knife_m']);wr=K[:3,:3]@r;wt=K[:3,:3]@t+K[:3,3];arm,pe,re=m.hand.kin.solve(wt+wr@PALM_OFFSET,wr,old['arm_rad']);q=np.array(p['joint_rad']);a=m.audit(r,t,q)
assert w['feasible'] and pe<.0002 and re<.002 and max(c['handle_overlap_radius_m'] for c in a.values())<1e-6 and min(c['blade_gap_m'] for c in a.values())>.002 and not p['cross_digit_intersections']
spec=json.loads((R/'cooked_wrench_hold_01.json').read_text());spec.update(tag='route_wrap_hold_03',arm_rad=arm.tolist(),joint_rad=q.tolist(),knife_pose_xyzw=np.r_[K[:3,3],Rotation.from_matrix(K[:3,:3]).as_quat()].tolist(),hand_command=w['hand_command'],scope='Route-terminal cooked-shape equilibrium endpoint diagnostic. Not pickup or regrasp.')
(R/'route_wrap_hold_03.json').write_text(json.dumps(spec,indent=2));print('ready',pe,re)
