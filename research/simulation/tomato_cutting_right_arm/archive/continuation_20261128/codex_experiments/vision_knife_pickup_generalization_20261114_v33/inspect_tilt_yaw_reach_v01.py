"""Bounded offline grasp-orientation/reach screen; no simulator or asset writes."""
from pathlib import Path
import json,sys,time,numpy as np
from scipy.spatial.transform import Rotation
from pxr import Usd
W=Path(__file__).resolve().parent;R=Path('/home/omen/teamwork_projects/tomato_cutting_right_arm');sys.path[:0]=[str(R/'scripts'),str(R/'rl')]
from reach_kinematics import ArmKinematics,PALM_OFFSET
from plan_contact_seating import HandGeometry
s=Usd.Stage.Open(str(W/'medium_original_handle_v01.usda'));kin=ArmKinematics(s);hand=HandGeometry(s);g=json.loads((W/'reports/pinch_geometry02.json').read_text());H0=np.array(json.loads((W/'reports/opposite_relative_grasp_candidate.json').read_text())['target_world_example']);p=W/'datasets/v13_teacher_matrix/train_medium_face180_00';tr=json.loads((p/'trajectory.json').read_text());pose=[x for x in tr if x['phase']=='settle'][-1]['knife_pose'];K=np.eye(4);K[:3,:3]=Rotation.from_quat(pose[3:]).as_matrix();K[:3,3]=pose[:3];axis=K[:3,0];anchor=K[:3,:3]@np.array([-.142,.007,0.])+K[:3,3];rows=[];seed=np.array(g['q']);start=time.monotonic()
for angle in [-5,5,-10,10,-15,15,-20,20,-30,30]:
 H=H0.copy();H[:3,3]+=axis*.011;turn=Rotation.from_euler('z',angle,degrees=True).as_matrix();H[:3,:3]=turn@H[:3,:3];H[:3,3]=anchor+turn@(H[:3,3]-anchor)
 q,pe,re=kin.solve(H[:3,3]+H[:3,:3]@PALM_OFFSET,H[:3,:3],seed);pre=H.copy();pre[2,3]+=.045;end=H.copy();end[2,3]+=.12;errors=[]
 if pe<.0002 and re<.002:
  for target in [pre,end]:
   _,a,b=kin.solve(target[:3,3]+target[:3,:3]@PALM_OFFSET,target[:3,:3],q);errors.append([a,b])
 row=dict(yaw_deg=angle,q=q.tolist(),position_error_m=pe,orientation_error_rad=re,hand_target_world=H.tolist(),hand_in_knife=(np.linalg.inv(K)@H).tolist(),endpoint_errors=errors);rows.append(row);print(angle,round(pe*1000,3),round(np.rad2deg(re),3),errors,flush=True)
 if time.monotonic()-start>90:break
(W/'reports/tilt_yaw_reach_v01.json').write_text(json.dumps(rows,indent=2))
