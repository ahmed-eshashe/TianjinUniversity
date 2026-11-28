"""Jointly screen contact-preserving thumb/index grasp and reachable wrist pose."""
from pathlib import Path
import json,sys,time
import numpy as np
from scipy.optimize import least_squares
from scipy.spatial.transform import Rotation
from scipy.spatial import ConvexHull
from pxr import Usd,UsdGeom
W=Path(__file__).resolve().parent;S=W.parent/'vision_knife_pickup_generalization_20261114_v33';R=Path('/home/omen/teamwork_projects/tomato_cutting_right_arm');sys.path[:0]=[str(R/'rl'),str(R/'scripts')]
from plan_contact_seating import HandGeometry
from reach_kinematics import PALM_OFFSET
m=HandGeometry(Usd.Stage.Open(str(S/'medium_original_handle_v01.usda')));kin=m.kin
hn=['right_rh_thumb_cmc_yaw','right_rh_thumb_cmc_pitch',*[f'right_rh_{f}_mcp_pitch' for f in ['index','middle','ring','pinky']]]
def matrix(p):
 t=np.eye(4);t[:3,:3]=Rotation.from_quat(p[3:]).as_matrix();t[:3,3]=p[:3];return t
p=S/'datasets/v13_teacher01/opposite';sample=json.loads((p/'balanced_before_lift.json').read_text());names=json.loads((p/'joint_names.json').read_text())['all'];q0=np.array([sample['q'][names.index(n)] for n in hn]);K0=matrix(sample['knife_pose']);H0=matrix(sample['hand_pose']);T=m.transforms(q0);anchors=[]
for part in ['thumb','index']:
 cs=[x for x in sample['contacts'] if x['part']==part];f=np.array([x['force_N'] for x in cs]);pt=np.average([x['point'] for x in cs],axis=0,weights=f);normal=np.average([x['normal'] for x in cs],axis=0,weights=f);normal/=np.linalg.norm(normal);body='right_rh_'+part+'_distal';B=H0@T[body];anchors.append({'body':body,'point_body':B[:3,:3].T@(pt-B[:3,3]),'normal_body':B[:3,:3].T@normal,'point_knife':K0[:3,:3].T@(pt-K0[:3,3]),'normal_knife':K0[:3,:3].T@normal})
p=S/'datasets/v46_preserve_established_grip_teacher/train_medium_face180_00';traj=json.loads((p/'trajectory.json').read_text());settled=[x for x in traj if x['phase']=='settle'][-1];K=matrix(settled['knife_pose']);seed=np.array([settled['q'][names.index(n)] for n in kin.names]);rel=np.linalg.inv(K0)@H0;goal=K@rel;qa0,pe,re=kin.solve(goal[:3,3]+goal[:3,:3]@PALM_OFFSET,goal[:3,:3],seed)
# Contacts may slide jointly along the unchanged handle. Wrist orientation and finger pose may adapt to arm reach.
lo=np.r_[kin.lower,[kin.limits[n][0]+.003 for n in hn],-.035];hi=np.r_[kin.upper,[min(kin.limits[n][1]-.003,v) for n,v in zip(hn,[1.2,.5,1.55,1.58,1.58,1.58])],.025]
# Keep non-pinching fingers open for the physical pinch candidate.
openq=q0.copy();openq[3:]=1.5
s=Usd.Stage.Open(str(S/'medium_original_handle_v01.usda'));kp=json.loads((S/'scene_config.json').read_text())['knife_path'];hv=np.array(UsdGeom.Mesh(s.GetPrimAtPath(kp+'/CollisionHandle')).GetPointsAttr().Get());hh=ConvexHull(hv);hv=hv[hh.vertices];bv=np.array(UsdGeom.Mesh(s.GetPrimAtPath(kp+'/CollisionBlade')).GetPointsAttr().Get());bh=ConvexHull(bv);bv=bv[bh.vertices]
def state(z):
 qa=z[:7];qh=z[7:13];along=z[13];p,r=kin.pose(qa);H=np.eye(4);H[:3,:3]=r;H[:3,3]=p-r@PALM_OFFSET;T=m.transforms(qh);e=[];ne=[]
 for a in current_anchors:
  B=H@T[a['body']];target=K[:3,:3]@(a['point_knife'])+K[:3,3];n=K[:3,:3]@a['normal_knife'];e.extend(B[:3,:3]@a['point_body']+B[:3,3]-target);ne.extend(B[:3,:3]@a['normal_body']-n)
 return H,T,np.array(e),np.array(ne)
def gap_report(H,T):
 rows={}
 for name,(v,eq) in m.meshes.items():
  B=np.linalg.inv(K)@H@T[name];vk=v@B[:3,:3].T+B[:3,3];vw=vk@K[:3,:3].T+K[:3,3]
  def sat(ov,oe):
   local=(ov-B[:3,3])@B[:3,:3];return max(float((local@eq[:,:3].T+eq[:,3]).min(0).max()),float((vk@oe[:,:3].T+oe[:,3]).min(0).max()))
  rows[name]={'board':float(vw[:,2].min()),'blade':sat(bv,bh.equations),'handle':sat(hv,hh.equations)}
 return rows
rows=[];start=time.monotonic()
for i,shift in enumerate([0.,.008]):
 # Project transferred anchors onto the actual handle boundary at each new longitudinal location.
 current_anchors=[]
 for a in anchors:
  a=dict(a);point=a['point_knife']+np.array([shift,0,0]);normal=a['normal_knife'];dots=hh.equations[:,:3]@normal;limits=-(hh.equations[:,:3]@point+hh.equations[:,3]);idx=np.flatnonzero(dots>1e-6);j=idx[np.argmin(limits[idx]/dots[idx])];a['point_knife']=point+normal*(limits[j]/dots[j]);a['normal_knife']=hh.equations[j,:3];current_anchors.append(a)
 prior=json.loads((W/'reports/pinch_screen_v02.json').read_text())['rows'][0]
 z0=np.r_[prior['arm_joint_rad'],prior['hand_joint_rad'],0.];z0[10:13]=1.5;z0=np.clip(z0,lo+1e-6,hi-1e-6)
 def residual(z):
  H,T,e,ne=state(z)
  # Weight Cartesian contacts most heavily; use modest normal and wrist regularization.
  heights=[]
  for name in ['right_rh_thumb_distal','right_rh_index_distal','right_rh_middle_distal','right_rh_ring_distal','right_rh_pinky_distal']:
   B=H@T[name];v=m.meshes[name][0];heights.append((v@B[:3,:3].T+B[:3,3])[:,2].min())
  # Each active fingertip must remain outside the supporting handle face.
  plane_gaps=[]
  for a in current_anchors:
   B=np.linalg.inv(K)@H@T[a['body']];v=m.meshes[a['body']][0];vk=v@B[:3,:3].T+B[:3,3];plane_gaps.append(float(((vk-a['point_knife'])@a['normal_knife']).min()))
  other_handle=[]
  for name in ['right_rh_middle_distal','right_rh_middle_proximal','right_rh_ring_distal','right_rh_ring_proximal','right_rh_pinky_distal','right_rh_pinky_proximal']:
   B=np.linalg.inv(K)@H@T[name];v,eq=m.meshes[name];vk=v@B[:3,:3].T+B[:3,3];local=(hv-B[:3,3])@B[:3,:3];other_handle.append(max(float((local@eq[:,:3].T+eq[:,3]).min(0).max()),float((vk@hh.equations[:,:3].T+hh.equations[:,3]).min(0).max())))
  return np.r_[e*300.,ne*6.,np.maximum(.003-np.array(other_handle),0)*3000.,np.maximum(.0003-np.array(plane_gaps),0)*3000.,np.maximum(.001-np.array(heights),0)*3000.,(z[10:13]-1.5)*.03,(z[:7]-qa0)*.02,(z[7:10]-q0[:3])*.03,z[13]*.2,Rotation.from_matrix(H[:3,:3]@goal[:3,:3].T).as_rotvec()*.02]
 sol=least_squares(residual,z0,bounds=(lo,hi),max_nfev=180,ftol=1e-9,xtol=1e-9,gtol=1e-8);H,T,e,ne=state(sol.x);gaps=gap_report(H,T);routes=[];seed=sol.x[:7]
 for dz in [.045,.002,.012,.08]:
  H2=H.copy();H2[2,3]+=dz;seed,p_err,r_err=kin.solve(H2[:3,3]+H2[:3,:3]@PALM_OFFSET,H2[:3,:3],seed);routes.append({'dz':dz,'position_error_m':p_err,'rotation_error_rad':r_err})
 qpre=sol.x[7:13].copy();qpre[1]=max(.015,qpre[1]-.015);qpre[2]-=.1;pre_gaps=gap_report(H,m.transforms(qpre));row={'index':i,'arm_joint_rad':sol.x[:7].tolist(),'hand_joint_rad':sol.x[7:13].tolist(),'hand_target_world':H.tolist(),'hand_in_knife':(np.linalg.inv(K)@H).tolist(),'contact_errors_mm':(np.linalg.norm(e.reshape(2,3),axis=1)*1000).tolist(),'normal_errors':np.linalg.norm(ne.reshape(2,3),axis=1).tolist(),'current_anchors':[{k:v.tolist() if isinstance(v,np.ndarray) else v for k,v in a.items()} for a in current_anchors],'along_shift_m':shift,'gaps':gaps,'pre_gaps':pre_gaps,'route_errors':routes,'nfev':sol.nfev,'wall_s':time.monotonic()-start};row['screen_pass']=min(g['blade'] for g in gaps.values())>.002 and min(g['board'] for g in gaps.values())>.0003 and min(g['board'] for g in pre_gaps.values())>.0003 and all(r['position_error_m']<.0003 and r['rotation_error_rad']<.003 for r in routes);row['screen_pass']=row['screen_pass'] and min(v['handle'] for v in pre_gaps.values())>.0001 and min(v['handle'] for v in gaps.values())>.0001;rows.append(row);(W/'reports/pinch_screen_v03.json').write_text(json.dumps({'anchors':[{k:v.tolist() if isinstance(v,np.ndarray) else v for k,v in a.items()} for a in anchors],'source_success':str(S/'datasets/v13_teacher01/opposite'),'target_knife_pose':K.tolist(),'rows':rows},indent=2));print('screen',i,row['screen_pass'],'contact mm',row['contact_errors_mm'],'normal',row['normal_errors'],'along',row['along_shift_m'],'board',min(g['board'] for g in gaps.values()),'blade',min(g['blade'] for g in gaps.values()),'route',routes,flush=True)
