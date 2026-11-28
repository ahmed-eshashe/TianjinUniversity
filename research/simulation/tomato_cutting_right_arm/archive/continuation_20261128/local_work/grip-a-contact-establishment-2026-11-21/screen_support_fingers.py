from pathlib import Path
import sys,json
import numpy as np
from scipy.spatial import ConvexHull
from pxr import Usd,UsdGeom
R=Path(__file__).resolve().parent;sys.path[:0]=['/home/omen/teamwork_projects/tomato_cutting_right_arm/rl','/home/omen/teamwork_projects/tomato_cutting_right_arm/scripts']
from offline_grasp_audit import HandGeometry,collider_inventory,convex_distance,overlap_radius
s=Usd.Stage.Open('/home/omen/Documents/Codex/experiments/vision_knife_pickup_guarded_approach_20261115_v52/medium_original_handle_v01.usda');m=HandGeometry(s);_,geo=collider_inventory(s,m);vs={n:v[0][0][ConvexHull(v[0][0]).vertices] for n,v in geo.items()};hv=np.array(UsdGeom.Mesh(s.GetPrimAtPath('/dual_ar5_o6/MountedKnife/CollisionHandle')).GetPointsAttr().Get());bv=np.array(UsdGeom.Mesh(s.GetPrimAtPath('/dual_ar5_o6/MountedKnife/CollisionBlade')).GetPointsAttr().Get());base=json.loads((R.parent/'grip-feasibility-review-2026-11-18/candidate_review.json').read_text())['candidates'][0];r=np.array(base['hand_rotation_in_knife']);t=np.array(base['hand_root_in_knife_m']);q0=np.array(base['joint_rad']);rows=[]
for j,part in [(4,'ring'),(5,'pinky')]:
 candidates=[]
 for a in np.arange(q0[j],.02,-.02):
  q=q0.copy();q[j]=a;links=m.transforms(q);geom={}
  for n,v in vs.items():
   l=links[n];geom[n]=(v@l[:3,:3].T+l[:3,3])@r.T+t
  parts=[n for n in geom if part in n];gap=min(convex_distance(geom[n],hv)['distance_m'] for n in parts);blade=min(convex_distance(geom[n],bv)['distance_m'] for n in parts);others=[n for n in geom if ('middle' in n or ('pinky' if part=='ring' else 'ring') in n)];selfov=max((overlap_radius(geom[n],geom[o]) for n in parts for o in others),default=0)
  candidates.append({'angle_rad':float(a),'handle_gap_m':gap,'blade_gap_m':blade,'cross_digit_overlap_radius_m':selfov})
  if gap<.0002 or blade<.002 or selfov>.00001:break
 rows.append({'part':part,'initial_angle_rad':float(q0[j]),'sweep':candidates,'near_contact_found':bool(candidates[-1]['handle_gap_m']<.0002 and candidates[-1]['blade_gap_m']>=.002 and candidates[-1]['cross_digit_overlap_radius_m']<=.00001)})
(R/'support_finger_screen.json').write_text(json.dumps(rows,indent=2));print([(r['part'],r['near_contact_found'],r['sweep'][-1]) for r in rows])
