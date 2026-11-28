"""Development-only wrist-placement screen; no physical model changes."""
from pathlib import Path
import json,sys,numpy as np
from scipy.spatial.transform import Rotation
from PIL import Image
W=Path(__file__).resolve().parent
ns={'__file__':str(W/'finalize_grasp_candidate.py')};exec((W/'finalize_grasp_candidate.py').read_text().split('candidates=[]')[0],ns)
m,K,gaps=ns['m'],ns['K'],ns['gaps'];from reach_kinematics import PALM_OFFSET
from visual_tripod_v03 import VisualGrasp
import torch;torch.set_num_threads(2)
est=VisualGrasp(W/'policies/grasp_vision_v02_expanded/best.pt',W/'grasp_calibration_v02.json')
saved=W.parent/'vision_knife_pickup_generalization_20261114_v33/head_images_v01/medium/validation_medium_face0_00'
p=est.predict(np.array(Image.open(saved/'rgb.png')),np.load(saved/'depth.npy'))
base=json.loads((W/'grasp_candidate_v09.json').read_text());H0=np.array(base['hand_target_world']);D=np.array(p['hand_target_world'])@np.linalg.inv(H0)
center_local=np.mean([t['point'] for t in base['targets']],axis=0);center=K[:3,:3]@center_local+K[:3,3]
rows=[]
for yaw in [0.,-5.,5.,-10.,10.,-15.,15.,-20.,20.]:
 Q=Rotation.from_euler('z',yaw,degrees=True).as_matrix();H=H0.copy();H[:3,:3]=Q@H0[:3,:3];H[:3,3]=center+Q@(H0[:3,3]-center)
 gp=gaps(H,base['pre_hand_joint_rad']);gc=gaps(H,base['hand_joint_rad']);actual=D@H
 q,pe,re=m.kin.solve(actual[:3,3]+actual[:3,:3]@PALM_OFFSET,actual[:3,:3],base['q'])
 row=dict(yaw_deg=yaw,position_mm=pe*1000,rotation_rad=re,pre_board_mm=min(g['board'] for g in gp.values())*1000,pre_blade_mm=min(g['blade'] for g in gp.values())*1000,pre_handle_mm=min(g['handle'] for g in gp.values())*1000,closed_blade_mm=min(g['blade'] for g in gc.values())*1000,closed_board_mm=min(g['board'] for g in gc.values())*1000,touch_gaps_mm={f:gc['right_rh_'+f+'_distal']['handle']*1000 for f in ['thumb','index','middle']},hand_target_world=H.tolist(),pre_gaps=gp,closed_gaps=gc)
 rows.append(row);print({k:v for k,v in row.items() if k not in ['hand_target_world','pre_gaps','closed_gaps']},flush=True)
(W/'reports/development_wrist_placement_screen.json').write_text(json.dumps(dict(scope='Same development validation image, CAD hand geometry only; native contact not qualified',rows=rows),indent=2))
