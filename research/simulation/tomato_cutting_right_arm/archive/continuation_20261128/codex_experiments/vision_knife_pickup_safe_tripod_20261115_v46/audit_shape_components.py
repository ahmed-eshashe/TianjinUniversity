"""Audit inherited development mechanics against the new visual routing and hold guard."""
from pathlib import Path
import json,hashlib,numpy as np,torch
from scipy.spatial.transform import Rotation
from PIL import Image
from focused_grasp_selector_v02 import FocusedGraspSelector,focused_input
W=Path(__file__).resolve().parent;E=W.parent;V=E/'vision_knife_pickup_visual_selection_20261115_v36';P=E/'vision_knife_pickup_reachable_tripod_20261115_v38';S=E/'vision_knife_pickup_support_finger_20261115_v39'
torch.set_num_threads(2);cp=W/'learned_models/supported_selector_v02/best.pt';saved=torch.load(cp,map_location='cpu',weights_only=False);assert saved['test_images_consumed']==0;model=FocusedGraspSelector().eval();model.load_state_dict(saved['state_dict']);classes=saved['classes'];assert classes==['legacy','wide_support','tripod_medium']
for new,old,root in [('controller_legacy_v17.py','controller_legacy_v15.py',P),('controller_wide_v18.py','controller_legacy_v16.py',S)]:
 restored=(W/new).read_text().replace("if phase in ['load_transfer','lift','hold'] and 'transfer_reference'","if phase in ['load_transfer','lift'] and 'transfer_reference'");assert restored==(root/old).read_text()
for n in ['sequence_legacy_v02.py','sequence_medium_v01.py','grasp_candidate_v09.json','grasp_candidate_v10.json','reachable_tripod_calibration_v01.json','visual_grasp_v02.py','grasp_calibration_v02.json','contact_budget.py','pickup_criteria.json','scene_config.json']:assert (W/n).read_bytes()==(P/n).read_bytes(),n
assert (W/'sequence_legacy_v03.py').read_bytes()==(S/'sequence_legacy_v03.py').read_bytes()
refs=[(V/'datasets/focused_validation01'/i,'legacy') for i in ['validation_short_face0_00','validation_short_face180_00']]+[(S/'datasets/support_development01'/i,'wide_support') for i in ['validation_wide_face0_01','validation_wide_face180_01']]+[(V/'datasets/focused_validation01'/i,'tripod_medium') for i in ['validation_medium_face0_01','validation_medium_face180_00']]+[(P/'datasets/reachable_tripod_development01'/i,'tripod_medium') for i in ['validation_medium_face0_00','validation_medium_face180_01']]
def matrix(p):
 T=np.eye(4);T[:3,:3]=Rotation.from_quat(p[3:]).as_matrix();T[:3,3]=p[:3];return T
rows=[]
for p,expected in refs:
 assert json.loads((p/'result.json').read_text())['success'];prediction=json.loads((p/'visual_prediction.json').read_text());rgb=np.array(Image.open(p/'vision_input_rgb.png'));dep=np.load(p/'vision_input_depth.npy')
 with torch.no_grad():prob=model(focused_input(rgb[None],dep[None],np.array(prediction['pixels'])[None])).softmax(-1)[0].numpy()
 selected=classes[int(prob.argmax())];assert selected==expected and prob.max()>=.95,(p,prob)
 if expected=='tripod_medium':
  ref=json.loads((p/'transfer_reference.json').read_text());H=np.array(ref['hand_from_knife']);g=np.array(ref['fixed_grip_point_in_knife'])
 else:
  s=json.loads((p/'support_finger_before_lift.json').read_text())['state'] if (p/'support_finger_before_lift.json').exists() else json.loads((p/'balanced_before_lift.json').read_text());H=np.array(s['relative_tool']);T=matrix(s['knife_pose']);points=np.array([c['point'] for c in s['contacts'] if c['part'] in ['thumb','index']]);g=(points.mean(0)-T[:3,3])@T[:3,:3]
 tr=json.loads((p/'trajectory.json').read_text());tr += [json.loads((p/'result.json').read_text())['last']];slip=[];rot=[]
 for s in tr:
  if s['phase'] not in ['load_transfer','lift','hold']:continue
  A=np.array(s['relative_tool']);slip.append(float(np.linalg.norm(A[:3,:3]@g+A[:3,3]-H[:3,:3]@g-H[:3,3])));rot.append(float(Rotation.from_matrix(A[:3,:3]@H[:3,:3].T).magnitude()))
 assert max(slip)<.01 and max(rot)<.261799,(p,max(slip),max(rot))
 rows.append(dict(path=str(p),expected=expected,selected=selected,confidence=float(prob.max()),max_saved_lift_hold_slip_m=max(slip),max_saved_lift_hold_rotation_rad=max(rot),native_pass=True))
r=dict(scope='Eight prior successful development episodes retain the same physical controller for their selected style. New selector matches every saved input. New hold guard checked on saved trajectory samples and final states; live integration and new independent trials remain required. Not eight new native runs.',checkpoint=str(cp),checkpoint_sha256=hashlib.sha256(cp.read_bytes()).hexdigest(),rows=rows,all_correct=True)
(W/'reports/shape_component_audit.json').write_text(json.dumps(r,indent=2));print(json.dumps(rows,indent=2))
