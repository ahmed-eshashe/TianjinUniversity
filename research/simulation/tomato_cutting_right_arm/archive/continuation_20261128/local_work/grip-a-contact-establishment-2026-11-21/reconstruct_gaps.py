from pathlib import Path
import json,sys
import numpy as np
from scipy.spatial.transform import Rotation
from scipy.spatial import ConvexHull
from pxr import Usd,UsdGeom
R=Path(__file__).resolve().parent;sys.path[:0]=['/home/omen/teamwork_projects/tomato_cutting_right_arm/rl','/home/omen/teamwork_projects/tomato_cutting_right_arm/scripts']
from offline_grasp_audit import HandGeometry,collider_inventory,convex_distance,overlap_radius
s=Usd.Stage.Open('/home/omen/Documents/Codex/experiments/vision_knife_pickup_guarded_approach_20261115_v52/medium_original_handle_v01.usda');m=HandGeometry(s);_,geo=collider_inventory(s,m);vs={n:v[0][0][ConvexHull(v[0][0]).vertices] for n,v in geo.items()};hv=np.array(UsdGeom.Mesh(s.GetPrimAtPath('/dual_ar5_o6/MountedKnife/CollisionHandle')).GetPointsAttr().Get());jn=json.loads((R.parent/'demonstration-pilot-run-2026-11-18/recording_pilot_medium_face0_00_on/joint_names.json').read_text())
def mat(p):
 M=np.eye(4);M[:3,:3]=Rotation.from_quat(p[3:]).as_matrix();M[:3,3]=p[:3];return M
out={}
for tag in ['touch_yield_01','preload_ramp_02','palm_support_04']:
 d=json.loads((R/tag/'physics_diagnostics.json').read_text());rows=[]
 for i in [0,19,49,95,len(d)-1]:
  c=d[i];H=np.linalg.inv(mat(c['knife_pose']))@mat(c['hand_pose']);q=np.array(c['q'])[jn['actor_indices']][7:];links=m.transforms(q);gaps={}
  for n,v in vs.items():
   if not (n.endswith('_distal') or 'hand_base' in n):continue
   l=links[n];vv=(v@l[:3,:3].T+l[:3,3])@H[:3,:3].T+H[:3,3];gaps[n]={'distance_mm':convex_distance(vv,hv)['distance_m']*1000,'overlap_radius_mm':overlap_radius(vv,hv)*1000}
  rows.append({'time_s':c['time_s'],'gaps':gaps})
 out[tag]=rows
(R/'reconstructed_contact_gaps.json').write_text(json.dumps(out,indent=2))
for tag,rows in out.items():
 for row in [rows[0],rows[-1]]:print(tag,row['time_s'],{k:(round(v['distance_mm'],2),round(v['overlap_radius_mm'],2)) for k,v in row['gaps'].items()})
