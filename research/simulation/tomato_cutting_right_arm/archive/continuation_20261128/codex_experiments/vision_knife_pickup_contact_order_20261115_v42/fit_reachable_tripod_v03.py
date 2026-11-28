"""Fit a new development grasp with measured finger-pad anchors, retaining contact laws."""
from pathlib import Path
import json,sys,numpy as np,time
from scipy.spatial.transform import Rotation
from scipy.optimize import least_squares
from PIL import Image
from pxr import Usd,UsdGeom
from scipy.spatial import ConvexHull
W=Path(__file__).resolve().parent;R=Path('/home/omen/teamwork_projects/tomato_cutting_right_arm');sys.path[:0]=[str(R/'scripts'),str(R/'rl')]
from plan_contact_seating import HandGeometry
from reach_kinematics import PALM_OFFSET
from visual_tripod_v03 import VisualGrasp
import torch;torch.set_num_threads(2)
s=Usd.Stage.Open(str(W/'medium_original_handle_v01.usda'));m=HandGeometry(s);kin=m.kin
base=json.loads((W/'grasp_candidate_v09.json').read_text());c=json.loads((W/'scene_config.json').read_text())
ref=W.parent/'vision_knife_pickup_visual_selection_20261115_v36/datasets/focused_validation01/validation_medium_face0_01'
d=json.loads((ref/'balanced_before_lift.json').read_text());pred0=json.loads((ref/'visual_prediction.json').read_text())
est=VisualGrasp(W/'policies/grasp_vision_v02_expanded/best.pt',W/'grasp_calibration_v02.json')
saved=W.parent/'vision_knife_pickup_generalization_20261114_v33/head_images_v01/medium/validation_medium_face0_00'
pred1=est.predict(np.array(Image.open(saved/'rgb.png')),np.load(saved/'depth.npy'))
def mat(p):
 T=np.eye(4);T[:3,:3]=Rotation.from_quat(p[3:]).as_matrix();T[:3,3]=p[:3];return T
D=np.array(pred1['hand_target_world'])@np.linalg.inv(np.array(pred0['hand_target_world']));K=D@mat(d['knife_pose']);desiredH=D@mat(d['hand_pose'])
anchors=[]
for part in ['thumb','index','middle']:
 a=max((x for x in d['contacts'] if x['part']==part),key=lambda x:x['force_N']);name='right_rh_'+part+'_distal';T=mat(d['body_poses'][d['body_names'].index(name)]);anchors.append(dict(name=name,point=T[:3,:3].T@(np.array(a['point'])-T[:3,3]),normal=T[:3,:3].T@np.array(a['normal']),goal=D[:3,:3]@np.array(a['point'])+D[:3,3],goal_normal=D[:3,:3]@np.array(a['normal'])))
hv=np.array(UsdGeom.Mesh(s.GetPrimAtPath(c['knife_path']+'/CollisionHandle')).GetPointsAttr().Get());hh=ConvexHull(hv);hv=hv[hh.vertices];bv=np.array(UsdGeom.Mesh(s.GetPrimAtPath(c['knife_path']+'/CollisionBlade')).GetPointsAttr().Get());bh=ConvexHull(bv);bv=bv[bh.vertices]
qh0=np.array(base['hand_joint_rad']);qa,_,_=kin.solve(desiredH[:3,3]+desiredH[:3,:3]@PALM_OFFSET,desiredH[:3,:3],base['q']);x0=np.r_[qa,qh0[:4]]
lo=np.r_[kin.lower,np.maximum([.2,.015,.5,.5],qh0[:4]-[.25,.06,.3,.3])];hi=np.r_[kin.upper,np.minimum([1.2,.315,1.45,1.45],qh0[:4]+[.25,.09,.3,.3])]
# Contact points may move within the same handle face rather than remain
# attached to one historical point on a finger pad.
for a in anchors:
 local=K[:3,:3].T@(a['goal']-K[:3,3]);candidate=np.where(np.abs(hh.equations[:,1])>.5)[0];i=candidate[np.argmin(np.abs(hh.equations[candidate,:3]@local+hh.equations[candidate,3]))];a['face']=hh.equations[i];a['local']=local
x0=np.r_[x0,np.zeros(6)];lo=np.r_[lo,np.tile([-.004,-.001],3)];hi=np.r_[hi,np.tile([.004,.001],3)]
def geometry(H,qh):
 vals=[];T=m.transforms(qh)
 for n,(v,eq) in m.meshes.items():
  B=np.linalg.inv(K)@H@T[n];vk=v@B[:3,:3].T+B[:3,3];world=vk@K[:3,:3].T+K[:3,3]
  def sat(ov,oe):return max(float((((ov-B[:3,3])@B[:3,:3])@eq[:,:3].T+eq[:,3]).min(0).max()),float((vk@oe[:,:3].T+oe[:,3]).min(0).max()))
  vals.append([world[:,2].min(),sat(bv,bh.equations),sat(hv,hh.equations)])
 return np.array(vals)
def state(x):
 qh=qh0.copy();qh[:4]=x[7:11];p,r=kin.pose(x[:7]);H=np.eye(4);H[:3,:3]=r;H[:3,3]=p-r@PALM_OFFSET;T=m.transforms(qh);ae=[];ne=[]
 for i,a in enumerate(anchors):
  local=a['local'].copy();local[0]+=x[11+2*i];local[2]+=x[12+2*i];face=a['face'];local[1]=-(face[0]*local[0]+face[2]*local[2]+face[3])/face[1];goal=K[:3,:3]@local+K[:3,3]
  M=H@T[a['name']];ae.append(M[:3,:3]@a['point']+M[:3,3]-goal);ne.append(M[:3,:3]@a['normal']-a['goal_normal'])
 pre=qh.copy();pre[1]-=.015;pre[2:4]-=.025
 return H,qh,np.array(ae),np.array(ne),geometry(H,qh),geometry(H,pre),pre
start=time.monotonic()
def fun(x):
 H,qh,ae,ne,g,gp,pre=state(x)
 return np.r_[ae.ravel()*1000,ne.ravel()*.6,np.maximum(.0005-gp[:,0],0)*2500,np.maximum(.002-gp[:,1],0)*2500,np.maximum(.0005-gp[:,2],0)*1500,np.maximum(.0005-g[:,0],0)*2500,np.maximum(.002-g[:,1],0)*2500,np.maximum(-.001-g[:,2],0)*1500,(x[:11]-x0[:11])*.03,x[11:]*30]
sol=least_squares(fun,np.clip(x0,lo+1e-8,hi-1e-8),bounds=(lo,hi),max_nfev=100,ftol=1e-7,xtol=1e-7,gtol=1e-7)
H,qh,ae,ne,g,gp,pre=state(sol.x);err=float(np.linalg.norm(ae,axis=1).max());passed=err<.0005 and gp[:,0].min()>.00049 and gp[:,1].min()>.00199 and gp[:,2].min()>.00049 and g[:,0].min()>.00049 and g[:,1].min()>.00199 and g[:,2].min()>-.00101
Hnom=np.array(base['hand_target_world'])@np.linalg.inv(np.array(pred1['hand_target_world']))@H
res=dict(scope='Development-only coupled arm/finger fit to measured pad anchors. No physics changes or native pass claimed.',wall_s=time.monotonic()-start,nfev=sol.nfev,pass_screen=bool(passed),max_anchor_error_m=err,normal_errors=np.linalg.norm(ne,axis=1).tolist(),hand_target_world=Hnom.tolist(),development_target_world=H.tolist(),q=sol.x[:7].tolist(),hand_joint_rad=qh.tolist(),pre_hand_joint_rad=pre.tolist(),pre_gaps_min=gp.min(0).tolist(),closed_gaps_min=g.min(0).tolist(),contact_face_shifts_m=sol.x[11:].reshape(3,2).tolist(),reference=str(ref),development_image=str(saved))
(W/'reports/development_coupled_grasp_fit_v03.json').write_text(json.dumps(res,indent=2));print(res)
