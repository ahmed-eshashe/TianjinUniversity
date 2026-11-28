"""Full cooked collider audit of the hypothetical board-supported endpoint."""
import json,inspect,numpy as np
from cooked_model import Model,R,W,convex_distance,overlap_radius
import offline_grasp_audit as audit
m=Model();source=inspect.getsource(audit.full_robot_self_check).replace("ROOT / 'docs/rl/phase3_physics.json'","W / 'scene_config.json'").replace("if not p.IsA(UsdGeom.Mesh) or not p.HasAPI(UsdPhysics.CollisionAPI): continue", "if str(p.GetPath()).startswith('/dual_ar5_o6/MountedKnife'): continue\n        if not p.IsA(UsdGeom.Mesh) or not p.HasAPI(UsdPhysics.CollisionAPI): continue").replace("v = np.array(UsdGeom.Mesh(p).GetPointsAttr().Get()); v = v @ matrix[:3, :3].T + matrix[:3, 3]\n        geometry.append((path, v, UsdPhysics.MeshCollisionAPI(p).GetApproximationAttr().Get()))", "for cv in cooked[str(p.GetPath())]['convexes']:\n            v=np.array(cv['vertices']);v=v@matrix[:3,:3].T+matrix[:3,3];geometry.append((path,v,'convexHull'))").replace('    overlaps = []; tested = 0','    return geometry,filtered\n    overlaps = []; tested = 0');ns=dict(vars(audit),W=W,cooked={c['path']:c for c in json.loads((R/'full_cooked_geometry_audit/cooked_shapes.json').read_text())});exec(source,ns);p=json.loads((R/'grounded_palm_target_screen.json').read_text());board=json.loads((W/'scene_config.json').read_text())['board_world_bounds'][1][2];rows=[]
for c in p['cases']:
 if not c['endpoint_screen_passed']:continue
 q=p['candidate']['joint_rad'];geom,filtered=ns['full_robot_self_check'](m.stage,m.hand,c['arm_q'],q);bad=[]
 for i,(pa,a,_) in enumerate(geom):
  for pb,b,_ in geom[i+1:]:
   if pa==pb or frozenset((pa,pb)) in filtered:continue
   ov=overlap_radius(a,b)
   if ov>1e-6:bad.append(dict(a=pa,b=pb,overlap_m=ov))
 K=np.array(c['knife_world']);knife=[v@K[:3,:3].T+K[:3,3] for v in m.handle+m.blade];nonhand=[]
 for name,v,_ in geom:
  if '/right_rh_' in name:continue
  ov=max(overlap_radius(v,h) for h in knife)
  if ov>1e-6:nonhand.append(dict(body=name,overlap_m=ov))
 z=min(float(v[:,2].min()-board) for name,v,_ in geom if '/right_rh_' in name or '/right_AR5_' in name);low=[dict(body=name,minimum=v.min(0).tolist(),maximum=v.max(0).tolist()) for name,v,_ in geom if ('/right_rh_' in name or '/right_AR5_' in name) and v[:,2].min()<0];row=dict(low_body_bounds=low,roll_deg=c['roll_from_actual_rest_deg'],self_intersections=bad,knife_nonhand_intersections=nonhand,minimum_right_body_board_plane_gap_m=z,passed=bool(not bad and not nonhand and z>.001),scope='Static cooked endpoint only. No acquisition or support-preserving path validation.');rows.append(row);print(row)
(R/'grounded_endpoint_bounds.json').write_text(json.dumps(rows,indent=2))
