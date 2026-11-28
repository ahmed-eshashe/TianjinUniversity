import inspect,json,numpy as np,sys
from cooked_model import Model,R,W
import offline_grasp_audit as audit
m=Model();source=inspect.getsource(audit.full_robot_self_check).replace("ROOT / 'docs/rl/phase3_physics.json'","W / 'scene_config.json'").replace("if not p.IsA(UsdGeom.Mesh) or not p.HasAPI(UsdPhysics.CollisionAPI): continue", "if str(p.GetPath()).startswith('/dual_ar5_o6/MountedKnife'): continue\n        if not p.IsA(UsdGeom.Mesh) or not p.HasAPI(UsdPhysics.CollisionAPI): continue")
source=source.replace("v = np.array(UsdGeom.Mesh(p).GetPointsAttr().Get()); v = v @ matrix[:3, :3].T + matrix[:3, 3]\n        geometry.append((path, v, UsdPhysics.MeshCollisionAPI(p).GetApproximationAttr().Get()))", "for cv in cooked[str(p.GetPath())]['convexes']:\n            v=np.array(cv['vertices']);v=v@matrix[:3,:3].T+matrix[:3,3];geometry.append((path,v,'convexHull'))")
ns=dict(vars(audit),W=W,cooked={c['path']:c for c in json.loads((R/'full_cooked_geometry_audit/cooked_shapes.json').read_text())});exec(source,ns);candidates=json.loads((R/'near_supported_elevated_candidates.json').read_text());spec=json.loads((R/'thumb_feature_hold_32b.json').read_text());rows=[]
for i,p in enumerate(candidates):
 if p.get('rotation_error_rad',99)>.002 or p['center_error_m']>.0002:continue
 report=ns['full_robot_self_check'](m.stage,m.hand,p['arm_rad'],p['candidate']['joint_rad']);geom_source=source.replace('    overlaps = []; tested = 0','    return geometry\n    overlaps = []; tested = 0');gns=dict(ns);exec(geom_source,gns);geom=gns['full_robot_self_check'](m.stage,m.hand,p['arm_rad'],p['candidate']['joint_rad']);from scipy.spatial.transform import Rotation
 K=np.eye(4);K[:3,:3]=Rotation.from_quat(p['knife_pose_xyzw'][3:]).as_matrix();K[:3,3]=p['knife_pose_xyzw'][:3];knife=[v@K[:3,:3].T+K[:3,3] for v in m.handle+m.blade];bad=[];z=[]
 for body,v,approx in geom:
  if '/right_rh_' in body or '/right_AR5_' in body:z.append(float(v[:,2].min()))
  if '/right_rh_' in body:continue
  overlap=max(audit.overlap_radius(v,kv) for kv in knife)
  if overlap>1e-6:bad.append(dict(body=body,overlap_m=overlap))
 kz=min(v[:,2].min() for v in knife);passed=not report['overlaps'] and not bad and min(z)>.005 and kz>.005;row=dict(index=i,passed=bool(passed),self_audit=report,knife_nonhand_intersections=bad,minimum_right_z_m=min(z),minimum_knife_z_m=float(kz));rows.append(row);print(i,passed,'self',report['overlaps'],'other',bad,'z',min(z),kz,flush=True)
(R/'near_supported_elevated_geometry_audit.json').write_text(json.dumps(rows,indent=2))
