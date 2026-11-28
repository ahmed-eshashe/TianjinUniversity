from pathlib import Path
import sys,json
import numpy as np
from scipy.spatial import ConvexHull
from pxr import Usd,UsdGeom,UsdPhysics
R=Path(__file__).resolve().parent;S=Path('/home/omen/teamwork_projects/tomato_cutting_right_arm');W=Path('/home/omen/Documents/Codex/experiments/vision_knife_pickup_guarded_approach_20261115_v52');sys.path[:0]=[str(S/'rl'),str(S/'scripts')]
from offline_grasp_audit import HandGeometry,convex_distance,overlap_radius
from reach_kinematics import PALM_OFFSET
class Model:
 def __init__(self):
  self.stage=Usd.Stage.Open(str(W/'medium_original_handle_v01.usda'));self.hand=HandGeometry(self.stage);self.shapes={};self.handle=[];self.blade=[];self.inventory=json.loads((R/'cooked_geometry_audit/cooked_shapes.json').read_text())
  for item in self.inventory:
   T=np.array(item['mesh_to_body']);shapes=[]
   for cv in item['convexes']:
    v=np.array(cv['vertices']);v=v@T[:3,:3].T+T[:3,3];shapes.append(v)
   if item['path'].endswith('/CollisionHandle'):self.handle+=shapes
   elif item['path'].endswith('/CollisionBlade'):self.blade+=shapes
   elif item['body'] in self.hand.paths:self.shapes.setdefault(item['body'],[]).extend(shapes)
  assert len(self.shapes)==len(self.hand.paths) and self.handle and self.blade
  api=UsdPhysics.MassAPI(self.stage.GetPrimAtPath('/dual_ar5_o6/MountedKnife'));self.mass=api.GetMassAttr().Get();self.com=np.array(api.GetCenterOfMassAttr().Get())
 def world(self,r,t,q):
  links=self.hand.transforms(q);return {n:[(v@links[n][:3,:3].T+links[n][:3,3])@r.T+t for v in vs] for n,vs in self.shapes.items()}
 def audit(self,r,t,q):
  world=self.world(r,t,q);result={}
  for n,vs in world.items():
   closest=min((convex_distance(v,h) for v in vs for h in self.handle),key=lambda d:d['distance_m'])
   result[n]={'handle':closest,'handle_overlap_radius_m':max(overlap_radius(v,h) for v in vs for h in self.handle),'blade_gap_m':min(convex_distance(v,h)['distance_m'] for v in vs for h in self.blade),'blade_overlap_radius_m':max(overlap_radius(v,h) for v in vs for h in self.blade)}
  return result
if __name__=='__main__':
 m=Model();d=json.loads((R.parent/'grip-feasibility-review-2026-11-18/candidate_review.json').read_text());p=json.loads((R.parent/'grip-a-refinement-2026-11-21/polished_candidate.json').read_text());cases={'baseline':d['candidates'][0],'refined_A':p};results={}
 for name,c in cases.items():
  a=m.audit(np.array(c['hand_rotation_in_knife']),np.array(c['hand_root_in_knife_m']),np.array(c['joint_rad']));results[name]=a;print(name,{n:round(v['handle']['distance_m']*1000,3) for n,v in a.items()})
 (R/'cooked_geometry_comparison.json').write_text(json.dumps({'mass_kg':m.mass,'com_local_m':m.com.tolist(),'cases':results},indent=2))
