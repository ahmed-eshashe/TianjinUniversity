from pathlib import Path
import json,hashlib,sys,os,ast,shutil
R=Path(__file__).resolve().parent;OLD=R.parent/'initial-palm-acquisition-2026-11-22';ring=R.parent/'ring-support-stability-2026-11-22';W=Path('/home/omen/Documents/Codex/experiments/vision_knife_pickup_guarded_approach_20261115_v52');out=R/sys.argv[1];assert shutil.disk_usage(R).free>1024**3;assert not out.exists()
for manifest in [R/'frozen_hashes.json',R/'previous_artifact_hashes.json']:
 for path,h in json.loads(manifest.read_text()).items():assert hashlib.sha256(Path(path).read_bytes()).hexdigest()==h,path
args=json.loads((ring/'closer_ring_repeat_54/launch_args.json').read_text());trajectory=json.loads((ring/'closer_ring_repeat_54/trajectory.json').read_text());rest=next(x for x in reversed(trajectory) if x['phase']=='settle');desired=json.loads((R/'assembled_route.json').read_text())['nodes'][0]['candidate']['cutting_pose'];args.update(output=str(out),dx=args['dx']+desired[0][3]-rest['knife_pose'][0],dy=args['dy']+desired[1][3]-rest['knife_pose'][1],record_demo=False,render=True);actor=W/'actor_guarded_approach_v02.py';original=actor.read_text();hook=R/'placement_hook_51.py';needle=" (out/'selected_execution_configuration.json').write_text";assert original.count(needle)==1;source=original.replace(needle," exec(compile(Path("+repr(str(hook))+").read_text(),"+repr(str(hook))+",'exec'),globals())\n"+needle)
needle=" exec(compile(sequence_source,str(W/sequence_name),'exec'),globals())\n capture('final')";assert source.count(needle)==1
replacement=""" assert sequence_name=='sequence_tripod_preflight_v01.py'
 marker='\\n retention_command_floor='
 assert sequence_source.count(marker)==1
 pre_lift_sequence=sequence_source.split(marker)[0]
 (out/'executed_pre_lift_sequence.py').write_text(pre_lift_sequence)
 exec(compile(pre_lift_sequence,str(W/sequence_name),'exec'),globals())
 exec(compile(Path(HOOKPATH).read_text(),HOOKPATH,'exec'),globals())
 capture('final')""".replace('HOOKPATH',repr(str(R/'prelift_ring_probe.py')))
source=source.replace(needle,replacement);ast.parse(source);base_functions={n.name:ast.dump(n,include_attributes=False) for n in ast.walk(ast.parse(original)) if isinstance(n,ast.FunctionDef)};new_functions={n.name:ast.dump(n,include_attributes=False) for n in ast.walk(ast.parse(source)) if isinstance(n,ast.FunctionDef)};assert all(new_functions.get(n)==v for n,v in base_functions.items());out.mkdir();(out/'executed_source.py').write_text(source);(out/'launch_args.json').write_text(json.dumps(args,indent=2));(out/'manifest.json').write_text(json.dumps(dict(scope='Original vision approach/closure/balance, then isolated ring support probe on board. Stop before original retention latch/load transfer/lift. Core functions and physics unchanged; no reference reset.',baseline_sha256=hashlib.sha256(original.encode()).hexdigest(),baseline_functions_unchanged=True,training=False,demonstration_collection=False),indent=2));sys.argv=[str(actor)]
for k,v in args.items():
 if isinstance(v,bool):
  if v:sys.argv.append('--'+k.replace('_','-'))
 elif v is not None:sys.argv.extend(['--'+k.replace('_','-'),str(v)])
sys.path.insert(0,str(R));sys.path.insert(0,str(W));os.chdir(W);exec(compile(source,str(actor),'exec'),{'__name__':'__main__','__file__':str(actor)})
