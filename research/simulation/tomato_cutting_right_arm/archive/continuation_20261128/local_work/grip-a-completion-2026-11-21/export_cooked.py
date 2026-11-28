"""Isolated initialized endpoint hold test; not a pickup or demonstration."""
from pathlib import Path
import sys,json,hashlib,ast,os
R=Path(__file__).resolve().parent
W=Path('/home/omen/Documents/Codex/experiments/vision_knife_pickup_guarded_approach_20261115_v52')
actor=W/'actor_guarded_approach_v02.py';source=actor.read_text()
freeze=json.loads((R/'frozen_hashes.json').read_text());assert all(hashlib.sha256(Path(p).read_bytes()).hexdigest()==h for p,h in freeze.items())
review=json.loads((R/'endpoint.json').read_text());assert review['geometry_gate_pass']
out=R/'cooked_geometry_audit';assert not out.exists();out.mkdir()
base=json.loads(Path('/home/omen/Documents/Codex/experiments/vision_knife_pickup_guarded_qualification_20261115_v53/base_configuration.json').read_text());base.update(output=str(out),record_demo=False,render=True,scene=str(W/'medium_original_handle_v01.usda'))
prefix=source[:source.index(' control_stride=')]
prefix=prefix.replace(' dt=1/args.physics_hz;'," review=json.loads(Path("+repr(str(R/'endpoint.json'))+").read_text())\n dt=1/args.physics_hz;")
prefix=prefix.replace(" home['right_rh_thumb_ip']=", " for n,v in zip(kin.names,review['arm_rad']):home[n]=v\n for n,v in zip(hand_names,review['joint_rad']):home[n]=v\n home['right_rh_thumb_ip']=")
prefix=prefix.replace(' knife=RigidObject('," reset_pose=np.array(review['knife_pose_xyzw'])\n knife=RigidObject(")
observe=source[source.index(' def observe():'):source.index(' def tick(')]
suffix='''
 from pxr import UsdUtils,PhysicsSchemaTools
 from omni.physx import get_physx_cooking_interface
 from omni.physx.bindings._physx import PhysxCollisionRepresentationResult
 cooker=get_physx_cooking_interface();stage_id=UsdUtils.StageCache.Get().GetId(sim.stage).ToLongInt();xc=UsdGeom.XformCache();exports=[]
 for prim in sim.stage.Traverse():
  if not prim.IsA(UsdGeom.Mesh) or not prim.HasAPI(UsdPhysics.CollisionAPI):continue
  if not UsdPhysics.CollisionAPI(prim).GetCollisionEnabledAttr().Get():continue
  path=str(prim.GetPath())
  if '/right_rh_' not in path and not path.startswith(c['knife_path']):continue
  body=prim
  while body and not body.HasAPI(UsdPhysics.RigidBodyAPI):body=body.GetParent()
  if not body:continue
  results=[]
  def callback(result,convexes):
   assert result==PhysxCollisionRepresentationResult.RESULT_VALID,(path,result)
   for convex in convexes:results.append(dict(vertices=[[v.x,v.y,v.z] for v in convex.vertices],indices=list(convex.indices)))
  cooker.request_convex_collision_representation(stage_id=stage_id,collision_prim_id=PhysicsSchemaTools.sdfPathToInt(path),run_asynchronously=False,on_result=callback)
  rel=np.linalg.inv(np.array(xc.GetLocalToWorldTransform(body)).T)@np.array(xc.GetLocalToWorldTransform(prim)).T
  exports.append(dict(path=path,body=body.GetName(),body_path=str(body.GetPath()),mesh_to_body=rel.tolist(),approximation=UsdPhysics.MeshCollisionAPI(prim).GetApproximationAttr().Get(),convexes=results))
 (out/'cooked_shapes.json').write_text(json.dumps(exports))
 print('EXPORTED_COOKED_SHAPES',len(exports),flush=True)
except Exception:
 (out/'failure.txt').write_text(traceback.format_exc());traceback.print_exc()
finally:
 if app:app.close()
'''
patched=prefix+observe+suffix;ast.parse(patched);(out/'executed_source.py').write_text(patched);(out/'test_manifest.json').write_text(json.dumps({'source_actor_sha256':hashlib.sha256(source.encode()).hexdigest(),'scope':'Reuses baseline native physics setup and observe guards. Replaces initialization and sequence only in this separate test. No recorder or policy.','args':base},indent=2))
sys.argv=[str(actor)]
for k,v in base.items():
 if isinstance(v,bool):
  if v:sys.argv.append('--'+k.replace('_','-'))
 elif v is not None:sys.argv.extend(['--'+k.replace('_','-'),str(v)])
sys.path.insert(0,str(W));os.chdir(W)
scope={'__name__':'__main__','__file__':str(actor)}
exec(compile(patched,str(actor),'exec'),scope)
