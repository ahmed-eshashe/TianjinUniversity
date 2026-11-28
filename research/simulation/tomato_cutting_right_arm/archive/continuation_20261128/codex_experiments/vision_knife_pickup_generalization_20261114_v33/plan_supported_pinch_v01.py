"""Transfer measured successful contact anchors, optimizing fingers for arm reach."""
from pathlib import Path
import json,sys,numpy as np,time
from scipy.optimize import least_squares
from scipy.spatial.transform import Rotation
from pxr import Usd
W=Path(__file__).resolve().parent;R=Path('/home/omen/teamwork_projects/tomato_cutting_right_arm');sys.path[:0]=[str(R/'scripts'),str(R/'rl')]
from plan_contact_seating import HandGeometry
from reach_kinematics import PALM_OFFSET
s=Usd.Stage.Open(str(W/'medium_original_handle_v01.usda'));m=HandGeometry(s);kin=m.kin
p=W/'datasets/v13_teacher01/opposite';d=json.loads((p/'balanced_before_lift.json').read_text());names=json.loads((p/'joint_names.json').read_text())['all'];hn=['right_rh_thumb_cmc_yaw','right_rh_thumb_cmc_pitch','right_rh_index_mcp_pitch','right_rh_middle_mcp_pitch','right_rh_ring_mcp_pitch','right_rh_pinky_mcp_pitch'];q0=np.array([d['q'][names.index(n)] for n in hn])
def matrix(p):
 H=np.eye(4);H[:3,:3]=Rotation.from_quat(p[3:]).as_matrix();H[:3,3]=p[:3];return H
K0=matrix(d['knife_pose']);H0=matrix(d['hand_pose']);rel=np.linalg.inv(K0)@H0;T=m.transforms(q0);anchors=[]
for part in ['thumb','index']:
 c=max([x for x in d['contacts'] if x['part']==part],key=lambda x:x['force_N']);name='right_rh_'+part+'_distal';B=H0@T[name];point=np.array(c['point']);normal=np.array(c['normal']);anchors.append(dict(body=name,point_body=B[:3,:3].T@(point-B[:3,3]),normal_body=B[:3,:3].T@normal,point_knife=K0[:3,:3].T@(point-K0[:3,3]),normal_knife=K0[:3,:3].T@normal))
p=W/'datasets/v13_teacher_matrix/train_medium_face180_00';tr=json.loads((p/'trajectory.json').read_text());K=matrix([x for x in tr if x['phase']=='settle'][-1]['knife_pose']);original=K@rel;seed=np.array(json.loads((W/'reports/pinch_geometry02.json').read_text())['q']);rows=[]
for dz in [0.,.005,.010,.015,.020,.025]:
 # Closed finger articulation can adapt while the wrist orientation stays
 # aligned to the measured successful opposite-face grasp.
 H=original.copy();H[2,3]+=dz
 def residual(z):
  HH=H.copy();HH[:2,3]+=z[:2];q=q0.copy();q[:3]=z[2:];T=m.transforms(q);e=[]
  for a in anchors:
   B=HH@T[a['body']];pt=B[:3,:3]@a['point_body']+B[:3,3];normal=B[:3,:3]@a['normal_body'];target=K[:3,:3]@a['point_knife']+K[:3,3];nt=K[:3,:3]@a['normal_knife'];e.extend((pt-target)*1000);e.extend((normal-nt)*2.)
  return np.r_[e,z[:2]*1.,(z[2:]-q0[:3])*.01]
 lo=np.r_[[-.03,-.03],[.2,.015,.3]];hi=np.r_[[.03,.03],[.90,.315,1.15]];res=least_squares(residual,np.r_[[0.,0.],q0[:3]],bounds=(lo,hi),max_nfev=200,ftol=1e-10,xtol=1e-10,gtol=1e-10);H[:2,3]+=res.x[:2];q=q0.copy();q[:3]=res.x[2:];e=residual(res.x);qa,pe,re=kin.solve(H[:3,3]+H[:3,:3]@PALM_OFFSET,H[:3,:3],seed);errs=[]
 for z in [.045,.12]:
  J=H.copy();J[2,3]+=z;_,a,b=kin.solve(J[:3,3]+J[:3,:3]@PALM_OFFSET,J[:3,:3],qa);errs.append([a,b])
 T=m.transforms(q);gaps=[]
 for name in ['right_rh_thumb_distal','right_rh_index_distal']:
  B=H@T[name];v=m.meshes[name][0]@B[:3,:3].T+B[:3,3];gaps.append(float(v[:,2].min()))
 row=dict(raise_hand_m=dz,position_error_m=pe,orientation_error_rad=re,contact_error_mm=max(np.linalg.norm(e[:3]),np.linalg.norm(e[6:9])),hand_target_world=H.tolist(),hand_in_knife=(np.linalg.inv(K)@H).tolist(),hand_joint_rad=q.tolist(),arm_q=qa.tolist(),endpoint_errors=errs,minimum_finger_board_clearance_m=min(gaps));rows.append(row);print(dz,'contacts_mm',row['contact_error_mm'],'IK_mm',pe*1000,'angle',np.rad2deg(re),'end',errs,'fingers',q[:3],flush=True)
(W/'reports/supported_pinch_v01.json').write_text(json.dumps(rows,indent=2))
