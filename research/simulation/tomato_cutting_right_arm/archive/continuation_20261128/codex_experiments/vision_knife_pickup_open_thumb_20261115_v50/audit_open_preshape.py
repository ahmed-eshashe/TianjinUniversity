from pathlib import Path
import sys,json,numpy as np
from scipy.spatial import ConvexHull
from scipy.spatial.transform import Rotation
from pxr import Usd,UsdGeom
R=Path('/home/omen/teamwork_projects/tomato_cutting_right_arm');sys.path[:0]=[str(R/'scripts'),str(R/'rl')]
from plan_contact_seating import HandGeometry
W=Path(__file__).resolve().parent;E=W.parent;p=E/'vision_knife_pickup_corridor_qualification_20261115_v49/datasets/corridor_independent01/corridor_test_medium_face180_00';conf=json.loads((p/'configuration.json').read_text());c=json.loads((W/'scene_config.json').read_text());s=Usd.Stage.Open(conf['args']['scene']);h=HandGeometry(s);H=np.array(json.loads((p/'reach_adjustment.json').read_text())['selected']);t=json.loads((p/'trajectory.json').read_text());pose=np.array(t[-1]['knife_pose']);K=np.eye(4);K[:3,:3]=Rotation.from_quat(pose[3:]).as_matrix();K[:3,3]=pose[:3];row=json.loads((p/'selected_execution_configuration.json').read_text())['hand_configuration'];qh=np.array(row['pre_hand_joint_rad']);polys={}
for key in ['Handle','Blade']:
 v=np.array(UsdGeom.Mesh(s.GetPrimAtPath(c['knife_path']+'/Collision'+key)).GetPointsAttr().Get());cu=ConvexHull(v);polys[key]=(v[cu.vertices],cu.equations)
def gap(v,eq,T,key):
 other,oe=polys[key];inK=v@T[:3,:3].T+T[:3,3];inB=(other-T[:3,3])@T[:3,:3];return max(float((inB@eq[:,:3].T+eq[:,3]).min(0).max()),float((inK@oe[:,:3].T+oe[:,3]).min(0).max()))
results=[]
for pitch in [.015]:
 q=qh.copy();q[1]=pitch;links=h.transforms(q);gaps=[];board=[];blades=[];minparts={}
 for z in np.linspace(0,.045,91):
  T=H.copy();T[2,3]+=z
  for name,(v,eq) in h.meshes.items():
   if 'thumb' not in name and 'index' not in name and 'middle' not in name:continue
   V=T@links[name];G=np.linalg.inv(K)@V;gh=gap(v,eq,G,'Handle');gb=gap(v,eq,G,'Blade');b=float((v@V[:3,:3].T+V[:3,3])[:,2].min());gaps.append(gh);blades.append(gb);board.append(b);minparts[name]=min(minparts.get(name,100),gh)
 r=dict(thumb_pitch_rad=pitch,minimum_handle_gap_m=min(gaps),minimum_blade_gap_m=min(blades),minimum_board_gap_m=min(board),part_gaps=minparts);results.append(r);print(r,flush=True)
(W/'reports/open_thumb_all_finger_clearance.json').write_text(json.dumps(dict(case=str(p),scope='Offline convex-face separating-axis lower bound; native collision testing remains required',results=results),indent=2))
