from pathlib import Path
import json,sys,numpy as np
from scipy.spatial.transform import Rotation
from pxr import Usd
W=Path(__file__).resolve().parent;sys.path[:0]=['/home/omen/teamwork_projects/tomato_cutting_right_arm/scripts','/home/omen/teamwork_projects/tomato_cutting_right_arm/rl'];from plan_contact_seating import HandGeometry
m=HandGeometry(Usd.Stage.Open(str(W/'medium_original_handle_v01.usda')));p=W/'datasets/v42_retained_contact_teacher/train_medium_face180_00';names=json.loads((p/'joint_names.json').read_text())['all'];tr=json.loads((p/'trajectory.json').read_text());hn=['right_rh_thumb_cmc_yaw','right_rh_thumb_cmc_pitch','right_rh_index_mcp_pitch','right_rh_middle_mcp_pitch','right_rh_ring_mcp_pitch','right_rh_pinky_mcp_pitch'];rows=[]
for sec in [11.5,12.,13.,14.,15.,16.]:
 d=min(tr,key=lambda x:abs(x['sim_s']-sec));q=np.array([d['q'][names.index(n)] for n in hn]);pose=d['hand_pose'];H=np.eye(4);H[:3,:3]=Rotation.from_quat(pose[3:]).as_matrix();H[:3,3]=pose[:3];T=m.transforms(q);cs=[]
 for c in d['contacts']:
  if c['part'] not in ['thumb','pinky']:continue
  name='right_rh_'+c['part']+'_distal';i=1 if c['part']=='thumb' else 5;B=H@T[name];local=B[:3,:3].T@(np.array(c['point'])-B[:3,3]);a=q.copy();b=q.copy();a[i]+=.00001;b[i]-=.00001;A=H@m.transforms(a)[name];B=H@m.transforms(b)[name];deriv=(A[:3,:3]@local+A[:3,3]-B[:3,:3]@local-B[:3,3])/.00002;cs.append(dict(part=c['part'],force=c['force_N'],q=q[i],normal_lever_mm=float(deriv@np.array(c['normal']))*1000))
 row=dict(sim_s=d['sim_s'],contacts=cs);rows.append(row);print(row)
(W/'reports/pinky_force_direction.json').write_text(json.dumps(rows,indent=2))
