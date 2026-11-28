import json,inspect,itertools,numpy as np
from cooked_model import Model,R,W
from wrench_model import analyze
from scipy.spatial.transform import Rotation
import offline_grasp_audit as audit
m=Model();route=json.loads((R/'palm_first_route.json').read_text());spec=json.loads((R/'thumb_feature_hold_32b.json').read_text());K=np.array(route['start']['cutting_pose']);seed=np.array(spec['arm_rad']);source=inspect.getsource(audit.full_robot_self_check).replace("ROOT / 'docs/rl/phase3_physics.json'","W / 'scene_config.json'").replace("if not p.IsA(UsdGeom.Mesh) or not p.HasAPI(UsdPhysics.CollisionAPI): continue", "if str(p.GetPath()).startswith('/dual_ar5_o6/MountedKnife'): continue\n        if not p.IsA(UsdGeom.Mesh) or not p.HasAPI(UsdPhysics.CollisionAPI): continue")
source=source.replace("v = np.array(UsdGeom.Mesh(p).GetPointsAttr().Get()); v = v @ matrix[:3, :3].T + matrix[:3, 3]\n        geometry.append((path, v, UsdPhysics.MeshCollisionAPI(p).GetApproximationAttr().Get()))", "for cv in cooked[str(p.GetPath())]['convexes']:\n            v=np.array(cv['vertices']);v=v@matrix[:3,:3].T+matrix[:3,3];geometry.append((path,v,'convexHull'))")
ns=dict(vars(audit),W=W,cooked={c['path']:c for c in json.loads((R/'full_cooked_geometry_audit/cooked_shapes.json').read_text())});exec(source,ns);rows=[]
for node,p in [(0,route['start'])]+[(n['node'],n['candidate']) for n in route['nodes'][:2]]:
 r=np.array(p['hand_rotation_in_knife']);t=np.array(p['hand_root_in_knife_m']);rot=K[:3,:3]@r;root=K[:3,:3]@t+K[:3,3];q,pe,re=m.hand.kin.solve(root+rot@np.array([0,0,.065]),rot,seed);seed=q;check=ns['full_robot_self_check'](m.stage,m.hand,q,p['joint_rad']);row=dict(node=node,arm_rad=q.tolist(),position_error_m=pe,rotation_error_rad=re,self_check=check);rows.append(row);print(node,pe,re,'overlaps',len(check['overlaps']),flush=True)
(R/'prefix_self_audit.json').write_text(json.dumps(rows,indent=2));(R/'prefix_route_snapshot.json').write_text(json.dumps(dict(start=route['start'],nodes=route['nodes'][:2]),indent=2))
if len(route['nodes'])>=3:
 p=route['nodes'][2]['candidate'];checks=[]
 for excluded in range(2,6):
  mins=[0,.5,.5,.5,.5,.5];mins[excluded]=0;checks.append(dict(excluded_finger=excluded,minimum_loads=mins,wrench=analyze(m,p,part_min=mins)))
 (R/'third_node_support_audit.json').write_text(json.dumps(checks,indent=2));print('third node 3finger support',[x['wrench']['cases'][0]['feasible'] for x in checks])
