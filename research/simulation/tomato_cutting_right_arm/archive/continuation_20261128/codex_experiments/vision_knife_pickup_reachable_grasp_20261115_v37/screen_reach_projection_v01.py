from pathlib import Path
import json,sys,numpy as np
from pxr import Usd
W=Path(__file__).resolve().parent;S=W.parent/'vision_knife_pickup_generalization_20261114_v33';R=Path('/home/omen/teamwork_projects/tomato_cutting_right_arm');sys.path.insert(0,str(R/'scripts'))
from reach_kinematics import ArmKinematics,PALM_OFFSET
kin=ArmKinematics(Usd.Stage.Open(str(S/'medium_original_handle_v01.usda')));offset=np.array(json.loads((W/'tripod_visual_calibration_v03.json').read_text())['base_hand_to_pinch_hand']);q0=np.array(json.loads((W/'grasp_candidate_v09.json').read_text())['q']);rows=[]
for r in json.loads((S/'reports/vision_v02_expanded_validation.json').read_text())['rows']:
 H=np.array(r['prediction']['hand_target_world'])@offset;q,pe,re=kin.solve(H[:3,3]+H[:3,:3]@PALM_OFFSET,H[:3,:3],q0)
 if pe<.0002 and re<.002:continue
 accepted=pe<=.001 and re<=.006
 if accepted:
  p,rot=kin.pose(q);H[:3,:3]=rot;H[:3,3]=p-rot@PALM_OFFSET
 checks=[];seed=q.copy()
 for dz in [.045,0.,.012,.08]:
  T=H.copy();T[2,3]+=dz;seed,pe2,re2=kin.solve(T[:3,3]+T[:3,:3]@PALM_OFFSET,T[:3,:3],seed);checks.append({'dz_m':dz,'position_error_m':pe2,'orientation_error_rad':re2})
 rows.append(dict(id=r['id'],projection_accepted=accepted,projection_position_m=pe,projection_angle_rad=re,route_pass=accepted and all(x['position_error_m']<.0003 and x['orientation_error_rad']<.003 for x in checks),checks=checks))
(W/'reports/reach_projection_screen_v01.json').write_text(json.dumps(dict(scope='Offline candidate projection using only robot kinematics and image prediction; no actual knife pose. Physical grasp not yet tested with this adjustment.',rows=rows),indent=2));print(rows)
