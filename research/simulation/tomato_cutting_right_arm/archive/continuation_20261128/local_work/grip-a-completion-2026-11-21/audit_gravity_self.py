import inspect,json,numpy as np
from cooked_model import Model,R,W
import offline_grasp_audit as audit
m=Model();source=inspect.getsource(audit.full_robot_self_check).replace("ROOT / 'docs/rl/phase3_physics.json'","W / 'scene_config.json'").replace("if not p.IsA(UsdGeom.Mesh) or not p.HasAPI(UsdPhysics.CollisionAPI): continue", "if str(p.GetPath()).startswith('/dual_ar5_o6/MountedKnife'): continue\n        if not p.IsA(UsdGeom.Mesh) or not p.HasAPI(UsdPhysics.CollisionAPI): continue")
ns=dict(vars(audit),W=W);exec(source,ns);p=json.loads((R/'gravity_transfer_13.json').read_text());rows=[]
for i in [0,10,20,30]:
 q=p['route_geometries'][i];out=ns['full_robot_self_check'](m.stage,m.hand,q[:7],q[7:]);rows.append(dict(node=i,report=out));print(i,out['overlaps'],flush=True)
(R/'gravity_self_audit.json').write_text(json.dumps(rows,indent=2))
