from pathlib import Path
import json,sys,numpy as np
from pxr import Usd
R=Path('/home/omen/teamwork_projects/tomato_cutting_right_arm');sys.path.insert(0,str(R/'scripts'))
from reach_kinematics import ArmKinematics,PALM_OFFSET
W=Path(__file__).resolve().parent;c=json.loads((W/'scene_config.json').read_text());k=ArmKinematics(Usd.Stage.Open(c['scene']));k.lower[5]=max(k.lower[5],-.9);k.upper[5]=min(k.upper[5],.9)
f=W.parent/'vision_knife_pickup_reachable_qualification_20261115_v47/datasets/reachable_independent01/reachable_test_wide_face180_00';pred=json.loads((f/'visual_prediction.json').read_text());H=np.array(pred['base_hand_target_world']);axis=np.diff(np.array(pred['landmarks_world']),axis=0)[0];axis[2]=0;axis/=np.linalg.norm(axis);row=json.loads((W/'reports/pinch_geometry02.json').read_text());results=[]
for offset in [0,-.01,-.02,-.03,.01,.02,.03]:
 target=H.copy();target[:3,3]+=axis*offset;seed=row['q'];errs=[]
 for z in [0,.045,.12]:
  q,pe,re=k.solve(target[:3,3]+[0,0,z]+target[:3,:3]@PALM_OFFSET,target[:3,:3],seed);errs.append([pe,re,q[5]]);seed=q
 print(offset,errs,flush=True);results.append(dict(offset_m=offset,errors=errs))
(W/'reports/wrist_axial_shift_audit.json').write_text(json.dumps(results,indent=2))
