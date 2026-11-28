"""Prepare image-only use of the same physical pinch; does not launch validation."""
from pathlib import Path
import json,ast,numpy as np,hashlib
W=Path(__file__).resolve().parent;p=W/'datasets/tripod_teacher03/train_medium_face180_00'
base=np.array(json.loads((p/'teacher_target_override.json').read_text())['hand_target_world']);goal=np.array(json.loads((p/'geometry_teacher_target.json').read_text())['hand_target_world']);delta=np.linalg.inv(base)@goal
(W/'tripod_visual_calibration_v03.json').write_text(json.dumps({'base_hand_to_pinch_hand':delta.tolist(),'source_physical_target':str(p/'geometry_teacher_target.json'),'source_base_target':str(p/'teacher_target_override.json'),'scope':'Fixed calibrated grasp transform applied to learned image-only grasp landmarks. No runtime object truth or family/rest-face labels.'},indent=2))
(W/'visual_tripod_v03.py').write_text('''from pathlib import Path
import json,numpy as np
from visual_grasp_v02 import VisualGrasp as Base
class VisualGrasp(Base):
 def __init__(self,checkpoint,calibration,device='cpu'):
  super().__init__(checkpoint,calibration,device)
  self.offset=json.loads(Path(__file__).with_name('tripod_visual_calibration_v03.json').read_text())
 def predict(self,rgb,depth,blank=False):
  p=super().predict(rgb,depth,blank)
  p['base_hand_target_world']=p['hand_target_world']
  p['hand_target_world']=(np.array(p['hand_target_world'])@np.array(self.offset['base_hand_to_pinch_hand'])).tolist()
  p['scope']='Learned head-image grasp location/height/yaw, calibrated thumb/index pinch, engineered contact controller'
  return p
''')
s=(W/'teacher_tripod_v04.py').read_text();s=s.replace('args=a.parse_args();assert args.neutral_start',"args=a.parse_args();assert not args.teacher_target and args.teacher_along_shift==0. and args.teacher_wrist_yaw_deg==0., 'Image-only actor prohibits teacher overrides';assert args.neutral_start",1);s=s.replace("('head',c['camera_path'],320,240)","('head',c['camera_path'],640,480)");s=s.replace("pixels('distance_to_image_plane').squeeze().astype(np.float16)","pixels('distance_to_image_plane').squeeze().astype(np.float32)");s=s.replace(' from visual_grasp import VisualGrasp',' from visual_tripod_v03 import VisualGrasp',1);s=s.replace(" estimator=VisualGrasp(args.visual_checkpoint,W/'hybrid_calibration_v01.json')\n rgb,depth=current_images()", " estimator=VisualGrasp(args.visual_checkpoint,W/'grasp_calibration_v02.json')\n from head_camera_readiness import ready_head_images\n rgb,depth=ready_head_images(current_images,out/'camera_readiness.json')",1)
s=s.replace(" for name in ['visual_grasp.py','handle_vision.py','hybrid_calibration_v01.json']:"," for name in ['visual_tripod_v03.py','visual_grasp_v02.py','grasp_vision_v02.py','grasp_calibration_v02.json','tripod_visual_calibration_v03.json','head_camera_readiness.py']:",1)
a=s.index(' if args.teacher_target:\n  truth=');b=s.index(' pre=contact_T.copy();pre[2,3]+=.045\n q,pe,re=kin.solve',a);s=s[:a]+s[b:]
s=s.replace('State-informed three-finger placement/retention teacher, not learned pickup.', 'Image-only learned grasp with engineered three-finger contact controller.');s=s.replace('State-informed physical teacher with engineered thumb/index/middle controller and unchanged rigid contact. Object truth supplies target; not learned pickup.', 'Learned head RGB-D location/orientation with engineered thumb/index/middle controller and unchanged rigid contact. No object truth for grasp targeting.');ast.parse(s);assert "truth=np.array" not in s and "Geometry teacher" not in s;(W/'actor_tripod_v04.py').write_text(s);(W/'reports/vision_tripod_preparation_v04.json').write_text(json.dumps({'status':'prepared_not_validated','actor_sha256':hashlib.sha256(s.encode()).hexdigest(),'uses_object_truth_for_target':False,'physical_controller_source':'teacher_tripod_v04.py','full_motion_learned':False},indent=2));print('Prepared image-only actor; no camera qualification run yet.')
