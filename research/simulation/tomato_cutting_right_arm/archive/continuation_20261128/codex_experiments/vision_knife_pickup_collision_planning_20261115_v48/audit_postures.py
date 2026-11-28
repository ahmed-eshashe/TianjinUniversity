from pathlib import Path
import sys,json,numpy as np
from scipy.spatial.transform import Rotation
from pxr import Usd,UsdGeom,UsdPhysics
R=Path('/home/omen/teamwork_projects/tomato_cutting_right_arm');sys.path[:0]=[str(R/'scripts'),str(R/'rl')]
from reach_kinematics import ArmKinematics,PALM_OFFSET
from plan_contact_seating import HandGeometry
W=Path(__file__).resolve().parent;c=json.loads((W/'scene_config.json').read_text());stage=Usd.Stage.Open(c['scene']);kin=ArmKinematics(stage);hg=HandGeometry(stage)
for case in ['validation_short_face0_00','validation_short_face180_00']:
 p=W/'datasets/shared_tripod_validation01'/case;pred=json.loads((p/'visual_prediction.json').read_text());T=np.array(pred['hand_target_world']);row=json.loads((W/'grasp_candidate_v09.json').read_text());tr=json.loads((p/'trajectory.json').read_text());names=json.loads((p/'joint_names.json').read_text())['all'];q0=np.array([tr[0]['q'][names.index(n)] for n in kin.names]);qh=row['pre_hand_joint_rad'];minz=min((v@((T@hg.transforms(qh)[name])[:3,:3]).T+(T@hg.transforms(qh)[name])[:3,3])[:,2].min() for name,(v,eq) in hg.meshes.items());raisez=max(0,.0015-minz);T[2,3]+=raisez;print(case,'raise',raisez,'nativeinitial',q0,flush=True)
 for label,seed in [('original',row['q']),('neutral',q0),('positive_elbow',[1.6,1.,.3,1.2,3.,.25,-.7])]:
  old=kin.lower.copy();kin.lower[3]=.04
  qs=[]
  for z in [.045,0.,.08]:
   P=T.copy();P[2,3]+=z;q,pe,re=kin.solve(P[:3,3]+P[:3,:3]@PALM_OFFSET,P[:3,:3],seed);qs.append(q.tolist());print(label,z,'err',pe,re,'q',q.round(4),flush=True)
  kin.lower=old
