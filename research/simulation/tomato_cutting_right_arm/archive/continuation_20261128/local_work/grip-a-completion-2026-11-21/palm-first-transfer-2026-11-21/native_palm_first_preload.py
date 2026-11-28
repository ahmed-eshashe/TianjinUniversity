from pathlib import Path
import sys,json,hashlib,ast,os
R=Path(__file__).resolve().parent;spec_path=Path(sys.argv[1]).resolve();spec=json.loads(spec_path.read_text());assert spec['geometry_gate_pass'];assert __import__('shutil').disk_usage(R).free>1024**3,'Need 1 GiB free before native run';out=R/spec['tag'];out.mkdir(exist_ok=False)
W=Path('/home/omen/Documents/Codex/experiments/vision_knife_pickup_guarded_approach_20261115_v52');actor=W/'actor_guarded_approach_v02.py';source=actor.read_text();freeze=json.loads((R/'frozen_hashes.json').read_text());assert all(hashlib.sha256(Path(p).read_bytes()).hexdigest()==h for p,h in freeze.items())
base=json.loads(Path('/home/omen/Documents/Codex/experiments/vision_knife_pickup_guarded_qualification_20261115_v53/base_configuration.json').read_text());base.update(output=str(out),record_demo=False,render=True,scene=str(W/'medium_original_handle_v01.usda'))
prefix=source[:source.index(' control_stride=')];prefix=prefix.replace(' dt=1/args.physics_hz;'," review=json.loads(Path("+repr(str(spec_path))+").read_text())\n dt=1/args.physics_hz;")
prefix=prefix.replace(" home['right_rh_thumb_ip']=", " for n,v in zip(kin.names,review['arm_rad']):home[n]=v\n for n,v in zip(hand_names,review['joint_rad']):home[n]=v\n home['right_rh_thumb_ip']=")
prefix=prefix.replace(' knife=RigidObject('," reset_pose=np.array(review['knife_pose_xyzw'])\n knife=RigidObject(")
observe=source[source.index(' def observe():'):source.index(' def tick(')]
suffix=(R/'palm_first_prefix_preload_loop.txt').read_text();patched=prefix+observe+suffix;ast.parse(patched);(out/'executed_source.py').write_text(patched);(out/'test_spec.json').write_text(json.dumps(spec,indent=2));(out/'test_manifest.json').write_text(json.dumps({'actor_sha256':hashlib.sha256(source.encode()).hexdigest(),'physics_setup':'Unmodified baseline simulation and actuator construction; original observe guard retained. Separate initialization and command loop.','spec':str(spec_path)},indent=2))
for helper in ['palm_first_prefix_preload_planner.py','cooked_model.py','palm_first_prefix_preload_loop.txt','prefix_route_snapshot.json']:
 (out/helper).write_bytes((R/helper).read_bytes())
sys.argv=[str(actor)]
for k,v in base.items():
 if isinstance(v,bool):
  if v:sys.argv.append('--'+k.replace('_','-'))
 elif v is not None:sys.argv.extend(['--'+k.replace('_','-'),str(v)])
sys.path.insert(0,str(W));os.chdir(W);exec(compile(patched,str(actor),'exec'),{'__name__':'__main__','__file__':str(actor)})
