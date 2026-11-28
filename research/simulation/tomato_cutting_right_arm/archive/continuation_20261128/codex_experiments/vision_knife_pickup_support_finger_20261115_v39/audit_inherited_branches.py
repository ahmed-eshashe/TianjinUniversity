"""Reusing parent validation only where execution is byte-for-byte unchanged."""
from pathlib import Path
import json,hashlib,sys,numpy as np
from pxr import Usd
W=Path(__file__).resolve().parent;P=W.parent/'vision_knife_pickup_visual_selection_20261115_v36';R=Path('/home/omen/teamwork_projects/tomato_cutting_right_arm');sys.path.insert(0,str(R/'scripts'))
from reach_kinematics import ArmKinematics,PALM_OFFSET
parent=(P/'actor_multi_grasp_v03.py').read_text();current=(W/'actor_multi_grasp_v05.py').read_text();start=current.index(' grasp_variant=grasp_profile\n');end=current.index(' profile_selection=dict(',start);restored=current[:start]+current[end:];restored=restored.replace('profile=grasp_profile,grasp_variant=grasp_variant,confidence=','profile=grasp_profile,confidence=');assert restored==parent
files=['controller_legacy_v15.py','sequence_legacy_v02.py','sequence_medium_v01.py','visual_tripod_v03.py','visual_grasp_v02.py','grasp_vision_v02.py','focused_grasp_selector.py','grasp_candidate_v09.json','contact_budget.py','pickup_criteria.json','scene_config.json','head_camera_readiness.py','reports/pinch_geometry02.json','reports/neutral_start.json','learned_models/focused_selector_v01/best.pt']
for n in files:assert (W/n).read_bytes()==(P/n).read_bytes(),n
rows=json.loads((P/'datasets/focused_validation01/results.json').read_text());result=[];g=json.loads((W/'grasp_candidate_v09.json').read_text());kin=ArmKinematics(Usd.Stage.Open(str(W/'medium_original_handle_v01.usda')))
for row in rows:
 p=P/'datasets/focused_validation01'/row['id'];profile=json.loads((p/'grasp_profile_selection.json').read_text())['profile'];record=dict(id=row['id'],profile=profile,parent_native_success=row['success'],alternative_branch_entered=False)
 if profile=='tripod_medium':
  H=np.array(json.loads((p/'visual_prediction.json').read_text())['hand_target_world']);q,pe,re=kin.solve(H[:3,3]+H[:3,:3]@PALM_OFFSET,H[:3,:3],g['q']);record.update(position_m=pe,rotation_rad=re);assert pe<=.001 and re<=.006
 result.append(record)
assert len(result)==6 and all(x['parent_native_success'] for x in result)
(W/'reports/inherited_branch_audit.json').write_text(json.dumps(dict(scope='Six parent live validations reused only for unchanged execution branches; not six additional trials. Blank-image rejection executes before the new branch and is unchanged.',source_equivalence_after_removing_new_branch=True,identical_files=files,parent_freeze=str(P/'FROZEN_CANDIDATE.json'),rows=result),indent=2));print(result)
