import sys,json
from pathlib import Path
import numpy as np
from pxr import Usd,UsdGeom
from scipy.spatial import ConvexHull
R=Path(__file__).resolve().parent;sys.path[:0]=['/home/omen/teamwork_projects/tomato_cutting_right_arm/rl','/home/omen/teamwork_projects/tomato_cutting_right_arm/scripts']
from offline_grasp_audit import HandGeometry,collider_inventory,convex_distance
p=json.loads((R.parent/'grip-a-refinement-2026-11-21/polished_candidate.json').read_text());s=Usd.Stage.Open('/home/omen/Documents/Codex/experiments/vision_knife_pickup_guarded_approach_20261115_v52/medium_original_handle_v01.usda');m=HandGeometry(s);_,geo=collider_inventory(s,m);hv=np.array(UsdGeom.Mesh(s.GetPrimAtPath('/dual_ar5_o6/MountedKnife/CollisionHandle')).GetPointsAttr().Get());r=np.array(p['hand_rotation_in_knife']);t=np.array(p['hand_root_in_knife_m']);q=np.array(p['joint_rad']);rows=[]
for j,part in [(1,'thumb'),(2,'index'),(3,'middle'),(4,'ring'),(5,'pinky')]:
 name='right_rh_'+part+'_distal';v=geo[name][0][0];v=v[ConvexHull(v).vertices]
 def gap(qq):
  l=m.transforms(qq)[name];return convex_distance((v@l[:3,:3].T+l[:3,3])@r.T+t,hv)
 g=gap(q);qq=q.copy();qq[j]+=.0001;gg=gap(qq)
 rows.append({'part':part,'gap_m':g['distance_m'],'gap_derivative_m_per_rad':(gg['distance_m']-g['distance_m'])/.0001,'witness':g})
(R/'contact_directions.json').write_text(json.dumps(rows,indent=2));print([(v['part'],v['gap_derivative_m_per_rad']) for v in rows])
