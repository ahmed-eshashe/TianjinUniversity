import inspect,json,numpy as np,sys
from cooked_model import Model,R,W
import offline_grasp_audit as audit
m=Model();source=inspect.getsource(audit.full_robot_self_check).replace("ROOT / 'docs/rl/phase3_physics.json'","W / 'scene_config.json'").replace("if not p.IsA(UsdGeom.Mesh) or not p.HasAPI(UsdPhysics.CollisionAPI): continue", "if str(p.GetPath()).startswith('/dual_ar5_o6/MountedKnife'): continue\n        if not p.IsA(UsdGeom.Mesh) or not p.HasAPI(UsdPhysics.CollisionAPI): continue")
source=source.replace("v = np.array(UsdGeom.Mesh(p).GetPointsAttr().Get()); v = v @ matrix[:3, :3].T + matrix[:3, 3]\n        geometry.append((path, v, UsdPhysics.MeshCollisionAPI(p).GetApproximationAttr().Get()))", "for cv in cooked[str(p.GetPath())]['convexes']:\n            v=np.array(cv['vertices']);v=v@matrix[:3,:3].T+matrix[:3,3];geometry.append((path,v,'convexHull'))")
ns=dict(vars(audit),W=W,cooked={c['path']:c for c in json.loads((R/'full_cooked_geometry_audit/cooked_shapes.json').read_text())});exec(source,ns);p=json.loads((R/sys.argv[1]).read_text());rows=[]
for i in [0,6,12,18,24,30]:
 q=p['route_geometries'][i];out=ns['full_robot_self_check'](m.stage,m.hand,q[:7],q[7:]);rows.append(dict(node=i,report=out));print(i,'overlaps',[(x['a'].rsplit('/',1)[-1],x['b'].rsplit('/',1)[-1],x['envelope_intersection_radius_m']) for x in out['overlaps']],flush=True)
(R/(p['tag']+'_self_audit.json')).write_text(json.dumps(rows,indent=2))
