from pathlib import Path
import json,sys
import numpy as np
from scipy.spatial import ConvexHull
from scipy.optimize import brentq
from pxr import Usd,UsdGeom
R=Path(__file__).resolve().parent;sys.path[:0]=['/home/omen/teamwork_projects/tomato_cutting_right_arm/rl','/home/omen/teamwork_projects/tomato_cutting_right_arm/scripts']
from offline_grasp_audit import HandGeometry,collider_inventory,convex_distance,overlap_radius
p=json.loads((R.parent/'grip-a-refinement-2026-11-21/polished_candidate.json').read_text());s=Usd.Stage.Open('/home/omen/Documents/Codex/experiments/vision_knife_pickup_guarded_approach_20261115_v52/medium_original_handle_v01.usda');m=HandGeometry(s);_,geo=collider_inventory(s,m);hv=np.array(UsdGeom.Mesh(s.GetPrimAtPath('/dual_ar5_o6/MountedKnife/CollisionHandle')).GetPointsAttr().Get());r=np.array(p['hand_rotation_in_knife']);t=np.array(p['hand_root_in_knife_m']);q=np.array(p['joint_rad']);qold=q.copy();vs={n:v[0][0][ConvexHull(v[0][0]).vertices] for n,v in geo.items()}
def world(n,qq):
 l=m.transforms(qq)[n];return (vs[n]@l[:3,:3].T+l[:3,3])@r.T+t
for j,part in [(1,'thumb'),(2,'index'),(3,'middle'),(4,'ring'),(5,'pinky')]:
 name='right_rh_'+part+'_distal';qq=q.copy()
 def objective(a):
  qq[j]=a;return convex_distance(world(name,qq),hv)['distance_m']-.00001
 q[j]=brentq(objective,q[j],q[j]+.02,xtol=1e-9)
checks={n:{'gap_m':convex_distance(world(n,q),hv)['distance_m'],'overlap_m':overlap_radius(world(n,q),hv)} for n in vs}
assert max(c['overlap_m'] for c in checks.values())<1e-6
e=json.loads((R/'endpoint.json').read_text());e['joint_rad']=q.tolist();e['scope']='Initialized near-touch diagnostic (10 micrometre fingertip clearance); not dynamically established contact or pickup.'
(R/'endpoint_seated.json').write_text(json.dumps(e,indent=2));(R/'seated_geometry.json').write_text(json.dumps({'angle_change_rad':(q-qold).tolist(),'checks':checks},indent=2));print('angle change',q-qold)
