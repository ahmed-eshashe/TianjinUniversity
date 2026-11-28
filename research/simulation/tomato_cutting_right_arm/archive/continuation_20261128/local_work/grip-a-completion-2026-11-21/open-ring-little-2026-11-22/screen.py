from pathlib import Path
import json,sys,numpy as np
from scipy.spatial.transform import Rotation
P=Path(__file__).resolve().parent;PRE=P.parent/'ring-supported-handover-2026-11-22';N=PRE/'native_handover_03';sys.path.insert(0,str(P.parent/'palm-force-clearance-2026-11-22'))
from search import m,signed
s=json.loads((N/'orientation_result.json').read_text())['last'];ids=json.loads((N/'joint_names.json').read_text())['actor_indices'];q=np.array(s['q'])[ids[7:]]
def mat(p):
 t=np.eye(4);t[:3,:3]=Rotation.from_quat(p[3:]).as_matrix();t[:3,3]=p[:3];return t
K=mat(s['knife_pose']);H=mat(s['hand_pose']);rel=np.linalg.inv(K)@H;rows=[]
for finger,j,angles in [('pinky',5,[90,80,70,60,50,45]),('ring',4,[70,68,65,60,55,50])]:
 for deg in angles:
  qq=q.copy();qq[j]=np.deg2rad(deg);world=m.world(rel[:3,:3],rel[:3,3],qq);audit=m.audit(rel[:3,:3],rel[:3,3],qq);row=dict(finger=finger,angle_deg=deg,distal_signed_handle_gap_m=signed(world['right_rh_'+finger+'_distal']),parts={n:v for n,v in audit.items() if finger in n});rows.append(row);print(finger,deg,row['distal_signed_handle_gap_m'],flush=True)
(P/'fixed_wrist_screen.json').write_text(json.dumps(dict(initial_hand_rad=q.tolist(),samples=rows),indent=2))
