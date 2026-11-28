from pathlib import Path
import sys,json,hashlib
import numpy as np
from scipy.spatial import ConvexHull
from scipy.spatial.transform import Rotation as Rot
from pxr import Usd,UsdGeom
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d.art3d import Poly3DCollection
R=Path(__file__).resolve().parent
SRC=Path('/home/omen/teamwork_projects/tomato_cutting_right_arm')
W=Path('/home/omen/Documents/Codex/experiments/vision_knife_pickup_guarded_approach_20261115_v52')
sys.path[:0]=[str(SRC/'rl'),str(SRC/'scripts')]
from plan_contact_seating import HandGeometry
from offline_grasp_audit import overlap_radius,convex_distance
from reach_kinematics import PALM_OFFSET
freeze=json.loads((R.parent/'knife-pickup-recording-pilot-2026-11-18/freeze.json').read_text())
assert all(hashlib.sha256(Path(p).read_bytes()).hexdigest()==h for p,h in freeze.items())
s=Usd.Stage.Open(str(W/'medium_original_handle_v01.usda'));model=HandGeometry(s)
hv=np.array(UsdGeom.Mesh(s.GetPrimAtPath('/dual_ar5_o6/MountedKnife/CollisionHandle')).GetPointsAttr().Get());bv=np.array(UsdGeom.Mesh(s.GetPrimAtPath('/dual_ar5_o6/MountedKnife/CollisionBlade')).GetPointsAttr().Get());hc=(hv.min(0)+hv.max(0))/2
old=json.loads((SRC/'docs/rl/refined_supported_wrap.json').read_text());seed=old['candidates'][0]
oldkr=Rot.from_quat(old['supported_sample']['knife_pose_xyzw'][3:]).as_matrix()
rr=oldkr.T@np.array(seed['hand_rotation_world']);tt=hc-rr@np.array(seed['handle_in_hand_m']);q=np.deg2rad([seed['thumb_yaw_deg'],seed['thumb_pitch_deg'],*[seed['finger_degrees'][f] for f in ['index','middle','ring','pinky']]])
case=[('A','Palm-supported wrap',rr,tt,q.copy()),('B','Forward handle wrap',rr,tt+np.array([-.012,0,0]),q.copy()),('C','Index-guided wrap',rr,tt.copy(),q.copy())];case[-1][4][2]=np.deg2rad(30)
# Baseline uses the recorded pose, only for visual comparison.
ep=R.parent/'demonstration-pilot-run-2026-11-18/recording_pilot_medium_face0_00_on'
last=json.loads((ep/'result.json').read_text())['last'];jn=json.loads((ep/'joint_names.json').read_text())
def matrix(p):
 m=np.eye(4);m[:3,:3]=Rot.from_quat(p[3:]).as_matrix();m[:3,3]=p[:3];return m
H=np.linalg.inv(matrix(last['knife_pose']))@matrix(last['hand_pose']);actualq=np.array(last['q'])[jn['actor_indices']][7:]
case.insert(0,('baseline','Existing successful pickup',H[:3,:3],H[:3,3],actualq))
polished=json.loads((R/'polished_candidate.json').read_text())
case=[case[0],('A_refined','Refined palm-supported wrap',np.array(polished['hand_rotation_in_knife']),np.array(polished['hand_root_in_knife_m']),np.array(polished['joint_rad']))]
names=jn['actor'][7:];limits=np.array([model.kin.limits[n] for n in names]);limits[1,1]=min(limits[1,1],model.kin.limits['right_rh_thumb_ip'][1]/1.86)
for i,f in enumerate(['index','middle','ring','pinky'],2):limits[i,1]=min(limits[i,1],model.kin.limits[f'right_rh_{f}_dip'][1]/.89)
rows=[];display=Rot.from_euler('x',90,degrees=True).as_matrix()
# Fixed knife cutting pose over the board for an endpoint-only arm reach test.
K=np.eye(4);K[:3,:3]=Rot.from_euler('z',90,degrees=True).as_matrix()@Rot.from_euler('x',90,degrees=True).as_matrix();K[:3,3]=np.array([-.10,-.78,.16])-K[:3,:3]@hc
armseed=np.array(last['q'])[jn['actor_indices']][:7]
for tag,title,r,t,q in case:
 print('Review',tag,flush=True);links=model.transforms(q);meshes={};checks={}
 for n,(v,eq) in model.meshes.items():
  l=links[n];v=(v@l[:3,:3].T+l[:3,3])@r.T+t;meshes[n]=v
  checks[n]={'handle_overlap_radius_mm':1000*overlap_radius(v,hv),'blade_overlap_radius_mm':1000*overlap_radius(v,bv)}
  dist=convex_distance(v,hv);checks[n]['handle_distance_result']=dist
 trials=[]
 for yaw in [-90,-60,-30,0,30,60,90,120,150,180]:
  trialK=K.copy();trialK[:3,:3]=Rot.from_euler('z',yaw,degrees=True).as_matrix()@Rot.from_euler('x',90,degrees=True).as_matrix();trialK[:3,3]=np.array([-.10,-.78,.16])-trialK[:3,:3]@hc
  worldR=trialK[:3,:3]@r;worldT=trialK[:3,:3]@t+trialK[:3,3]
  arm,pe,re=model.kin.solve(worldT+worldR@PALM_OFFSET,worldR,armseed);trials.append((pe+.15*re,arm,pe,re,trialK,yaw))
 _,arm,pe,re,K,yaw=min(trials,key=lambda a:a[0])
 floor=min(((v@K[:3,:3].T+K[:3,3])[:,2].min()) for v in meshes.values())
 row=dict(id=tag,title=title,hand_rotation_in_knife=r.tolist(),hand_root_in_knife_m=t.tolist(),joint_rad=q.tolist(),joint_limits_pass=bool(np.all(q>=limits[:,0]-1e-6)&np.all(q<=limits[:,1]+1e-6)),geometry=checks,endpoint_arm_position_error_mm=pe*1000,endpoint_arm_orientation_error_deg=np.rad2deg(re),cutting_yaw_deg=yaw,endpoint_arm_rad=arm.tolist(),endpoint_hand_board_clearance_mm=floor*1000,knife_cutting_pose=K.tolist(),dynamic_validation=False)
 rows.append(row)
 fig=plt.figure(figsize=(14,5),facecolor='#eef2f6')
 for j,(elev,az) in enumerate([(30,-60),(30,110)]):
  ax=fig.add_subplot(1,2,j+1,projection='3d');ax.set_facecolor('#eef2f6')
  items=[('handle',hv),('blade',bv),*meshes.items()]
  for n,v in items:
   vv=v@display.T;h=ConvexHull(vv)
   color=('#543c29' if n=='handle' else '#b8c6d2' if n=='blade' else '#e3a34c' if 'thumb' in n else '#5c91be' if 'hand_base' not in n else '#d9e0e5')
   light=np.array([-.4,-.5,.8]);light/=np.linalg.norm(light);intensity=.5+.5*np.maximum(h.equations[:,:3]@light,0);colors=np.array(matplotlib.colors.to_rgb(color))[None,:]*intensity[:,None];coll=Poly3DCollection(vv[h.simplices],facecolors=colors);ax.add_collection3d(coll)
  allv=np.concatenate([v@display.T for _,v in items]);cen=(allv.min(0)+allv.max(0))/2;rad=max(np.ptp(allv,axis=0))/2+.015
  ax.set_xlim(cen[0]-rad,cen[0]+rad);ax.set_ylim(cen[1]-rad,cen[1]+rad);ax.set_zlim(cen[2]-rad,cen[2]+rad);ax.set_box_aspect([1,1,1],zoom=1.65);ax.view_init(elev=elev,azim=az);ax.set_axis_off();ax.set_proj_type('ortho');ax.set_title(['View 1','Opposite side'][j],fontsize=12)
 fig.suptitle(title,fontsize=18,fontweight='bold');fig.text(.5,.06,'Actual robot/knife convex geometry | Static pose proposal — not a proven firm grip',ha='center',fontsize=12);fig.text(.5,.025,'Grey: palm    Blue: fingers    Gold: thumb    Brown: handle',ha='center',fontsize=11)
 fig.subplots_adjust(left=0,right=1,bottom=.08,top=.9,wspace=0);fig.savefig(R/f'{tag}_candidate.png',dpi=160);plt.close(fig)
 def default(x):
  if isinstance(x,np.ndarray):return x.tolist()
  if isinstance(x,np.generic):return x.item()
  raise TypeError(type(x))
 (R/'candidate_review.json').write_text(json.dumps({'scope':'Offline geometric review only; no simulation, collection, or training','joint_names':names,'effective_limits_deg':np.rad2deg(limits).tolist(),'candidates':rows},indent=2,default=default))
assert all(hashlib.sha256(Path(p).read_bytes()).hexdigest()==h for p,h in freeze.items())
(R/'baseline_preservation.json').write_text(json.dumps({'verified_hashes':len(freeze),'unchanged':True},indent=2))
