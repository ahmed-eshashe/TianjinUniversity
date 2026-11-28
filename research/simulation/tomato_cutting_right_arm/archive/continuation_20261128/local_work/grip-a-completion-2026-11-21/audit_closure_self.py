import inspect,json,numpy as np,sys
from cooked_model import Model,R,W
import offline_grasp_audit as audit
m=Model();source=inspect.getsource(audit.full_robot_self_check).replace("ROOT / 'docs/rl/phase3_physics.json'","W / 'scene_config.json'").replace("if not p.IsA(UsdGeom.Mesh) or not p.HasAPI(UsdPhysics.CollisionAPI): continue", "if str(p.GetPath()).startswith('/dual_ar5_o6/MountedKnife'): continue\n        if not p.IsA(UsdGeom.Mesh) or not p.HasAPI(UsdPhysics.CollisionAPI): continue")
source=source.replace("v = np.array(UsdGeom.Mesh(p).GetPointsAttr().Get()); v = v @ matrix[:3, :3].T + matrix[:3, 3]\n        geometry.append((path, v, UsdPhysics.MeshCollisionAPI(p).GetApproximationAttr().Get()))", "for cv in cooked[str(p.GetPath())]['convexes']:\n            v=np.array(cv['vertices']);v=v@matrix[:3,:3].T+matrix[:3,3];geometry.append((path,v,'convexHull'))")
ns=dict(vars(audit),W=W,cooked={c['path']:c for c in json.loads((R/'full_cooked_geometry_audit/cooked_shapes.json').read_text())});exec(source,ns);name=sys.argv[1];p=json.loads((R/name/'result.json').read_text());rows=[]
for i in sorted(set([0,len(p['samples'])//2,len(p['samples'])-1])):
 q=p['samples'][i]['actual_q'];out=ns['full_robot_self_check'](m.stage,m.hand,q[:7],q[7:]);out['scope']='Discrete actual arm/active-hand pose with mimic followers reconstructed, baseline left home, runtime cooked shapes. Not continuous collision certification.';rows.append(dict(sample=i,sim_s=p['samples'][i]['sim_s'],report=out));print(i,'overlaps',out['overlaps'],flush=True)
(R/(name+'_sampled_self_audit.json')).write_text(json.dumps(rows,indent=2))
