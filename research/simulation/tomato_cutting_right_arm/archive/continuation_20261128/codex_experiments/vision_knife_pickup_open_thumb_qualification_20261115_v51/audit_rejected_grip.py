"""Post-test geometry diagnosis only. Never consumed by the frozen actor."""
from pathlib import Path
import json,sys
import numpy as np
from scipy.spatial import ConvexHull
from scipy.spatial.transform import Rotation
from pxr import Usd,UsdGeom
R=Path('/home/omen/teamwork_projects/tomato_cutting_right_arm')
sys.path[:0]=[str(R/'scripts'),str(R/'rl')]
from plan_contact_seating import HandGeometry
W=Path(__file__).resolve().parent
P=W/'datasets/open_thumb_independent01/open_thumb_test_medium_face180_00'
cfg=json.loads((P/'configuration.json').read_text())
stage=Usd.Stage.Open(cfg['args']['scene']);hand=HandGeometry(stage)
scene=json.loads((W.parent/'vision_knife_pickup_open_thumb_20261115_v50/scene_config.json').read_text())
records=json.loads((P/'trajectory.json').read_text());last=records[-1]
def matrix(p):
 t=np.eye(4);t[:3,:3]=Rotation.from_quat(p[3:]).as_matrix();t[:3,3]=p[:3];return t
K=matrix(last['knife_pose']);H=matrix(last['hand_pose'])
polys={}
for key in ['Handle','Blade']:
 v=np.array(UsdGeom.Mesh(stage.GetPrimAtPath(scene['knife_path']+'/Collision'+key)).GetPointsAttr().Get());h=ConvexHull(v);polys[key]=(v[h.vertices],h.equations)
def gaps(name,T):
 v,eq=hand.meshes[name];G=np.linalg.inv(K)@T;values={}
 for key,(ov,oe) in polys.items():
  local=(ov-G[:3,3])@G[:3,:3];vk=v@G[:3,:3].T+G[:3,3]
  values[key]=max(float((local@eq[:,:3].T+eq[:,3]).min(0).max()),float((vk@oe[:,:3].T+oe[:,3]).min(0).max()))
 values['board']=float((v@T[:3,:3].T+T[:3,3])[:,2].min())
 return values
actual={n:gaps(n,matrix(last['body_poses'][last['body_names'].index(n)])) for n in hand.meshes if any(f in n for f in ['index','middle','thumb'])}
selected=json.loads((P/'selected_execution_configuration.json').read_text())['hand_configuration']
q=np.array(selected['pre_hand_joint_rad']);sweep=[]
for angle in np.linspace(q[2],min(1.45,selected['hand_joint_rad'][2]+.1),31):
 q[2]=angle;links=hand.transforms(q);g=gaps('right_rh_index_distal',H@links['right_rh_index_distal']);sweep.append(dict(index_rad=float(angle),**g))
target=np.array(json.loads((P/'reach_adjustment.json').read_text())['selected'])
report=dict(scope='Post-test diagnosis using saved ground truth; not actor input, not an independent pass, convex face-axis gaps are conservative',case=str(P),actual_part_gaps_m=actual,index_sweep=sweep,actual_hand_target_translation_error_mm=float(np.linalg.norm(H[:3,3]-target[:3,3])*1000),actual_hand_target_rotation_error_deg=float(Rotation.from_matrix(H[:3,:3]@target[:3,:3].T).magnitude()*180/np.pi),minimum_index_swept_handle_gap_mm=min(x['Handle'] for x in sweep)*1000,zero_contact_throughout_close=all(max(r['loads'].values())==0 for r in records if r['phase']=='close'))
(W/'reports').mkdir(exist_ok=True);(W/'reports/rejected_grip_geometry.json').write_text(json.dumps(report,indent=2)+'\n')
print(json.dumps({k:v for k,v in report.items() if k!='index_sweep'},indent=2))
