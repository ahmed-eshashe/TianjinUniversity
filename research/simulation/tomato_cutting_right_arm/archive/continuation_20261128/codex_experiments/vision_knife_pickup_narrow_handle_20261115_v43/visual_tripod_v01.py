from pathlib import Path
import json,numpy as np
from visual_grasp_v02 import VisualGrasp as Base
class VisualGrasp(Base):
 def __init__(self,checkpoint,calibration,device='cpu'):
  super().__init__(checkpoint,calibration,device)
  self.offset=json.loads(Path(__file__).with_name('tripod_visual_calibration_v01.json').read_text())
 def predict(self,rgb,depth,blank=False):
  p=super().predict(rgb,depth,blank)
  p['base_hand_target_world']=p['hand_target_world']
  p['hand_target_world']=(np.array(p['hand_target_world'])@np.array(self.offset['base_hand_to_pinch_hand'])).tolist()
  p['scope']='Learned head-image grasp location/height/yaw, calibrated thumb/index pinch, engineered contact controller'
  return p
