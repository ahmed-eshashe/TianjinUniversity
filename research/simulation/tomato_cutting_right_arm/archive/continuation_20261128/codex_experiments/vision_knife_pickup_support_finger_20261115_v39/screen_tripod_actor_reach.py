from pathlib import Path
import json,sys,numpy as np
from pxr import Usd
W=Path(__file__).resolve().parent;S=W.parent/'vision_knife_pickup_generalization_20261114_v33';R=Path('/home/omen/teamwork_projects/tomato_cutting_right_arm');sys.path.insert(0,str(R/'scripts'))
from reach_kinematics import ArmKinematics,PALM_OFFSET
kin=ArmKinematics(Usd.Stage.Open(str(S/'medium_original_handle_v01.usda')));offset=np.array(json.loads((W/'tripod_visual_calibration_v01.json').read_text())['base_hand_to_pinch_hand']);q0=np.array(json.loads((W/'grasp_candidate_v07.json').read_text())['q']);rows=[]
for r in json.loads((S/'reports/vision_v02_expanded_validation.json').read_text())['rows']:
 H=np.array(r['prediction']['hand_target_world'])@offset;checks=[];seed=q0.copy()
 for dz in [.045,0.,.012,.08]:
  T=H.copy();T[2,3]+=dz;seed,pe,re=kin.solve(T[:3,3]+T[:3,:3]@PALM_OFFSET,T[:3,:3],seed);checks.append({'dz_m':dz,'position_error_m':pe,'orientation_error_rad':re})
 rows.append({'id':r['id'],'reach_pass':all(x['position_error_m']<.0003 and x['orientation_error_rad']<.003 for x in checks),'checks':checks})
(W/'reports/vision_tripod_reach_v01_validation.json').write_text(json.dumps({'scope':'Offline reach screen from12 saved validation predictions only; no pickup success claim and no independent tests used','rows':rows},indent=2));print([(r['id'],r['reach_pass']) for r in rows])
