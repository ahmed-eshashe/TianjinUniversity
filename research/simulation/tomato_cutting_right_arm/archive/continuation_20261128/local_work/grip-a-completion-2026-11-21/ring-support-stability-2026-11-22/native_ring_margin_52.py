from pathlib import Path
import json,hashlib,sys,os,ast,shutil
R=Path(__file__).resolve().parent;tag=sys.argv[1];out=R/tag;assert shutil.disk_usage(R).free>1024**3;plan=json.loads((R/'placement_route_audit_51.json').read_text());assert plan['passed'];out.mkdir(exist_ok=False)
W=Path('/home/omen/Documents/Codex/experiments/vision_knife_pickup_guarded_approach_20261115_v52');actor=W/'actor_guarded_approach_v02.py';source=actor.read_text();freeze=json.loads((R/'frozen_hashes.json').read_text());assert all(hashlib.sha256(Path(p).read_bytes()).hexdigest()==h for p,h in freeze.items());P=R.parent.parent/'demonstration-pilot-run-2026-11-18/recording_pilot_medium_face0_00_on';args=json.loads((P/'configuration.json').read_text())['args'];args.update(output=str(out),record_demo=False,render=True)
needle=" (out/'selected_execution_configuration.json').write_text";hook=R/'placement_hook_51.py';insert=" exec(compile(Path("+repr(str(hook))+").read_text(),"+repr(str(hook))+",'exec'),globals())\n";assert source.count(needle)==1;patched=source.replace(needle,insert+needle)
needle2=" exec(compile(sequence_source,str(W/sequence_name),'exec'),globals())\n capture('final')";hook2=R/'ring_margin_hook_52.py';replacement=" exec(compile(sequence_source,str(W/sequence_name),'exec'),globals())\n control_hz_bridge=20.\n exec(compile(Path("+repr(str(hook2))+").read_text(),"+repr(str(hook2))+",'exec'),globals())\n capture('final')";assert patched.count(needle2)==1;patched=patched.replace(needle2,replacement);ast.parse(patched);(out/'executed_source.py').write_text(patched)
for f in ['placement_hook_51.py','ring_margin_hook_52.py','recruitment_planner.py','cooked_model.py','placement_route_audit_51.json']:(out/f).write_bytes((R/f).read_bytes())
(out/'launch_args.json').write_text(json.dumps(args,indent=2));(out/'manifest.json').write_text(json.dumps(dict(baseline_sha256=hashlib.sha256(source.encode()).hexdigest(),source_changes=['Insert fixed visual target/preshape placement before original sequence','Append isolated ring target-band experiment after original pickup; all previous guards and target bounds retained'],physics_and_tick_and_observer_and_sequence_unchanged=True,training=False,demonstration_collection=False),indent=2));sys.argv=[str(actor)]
for k,v in args.items():
 if isinstance(v,bool):
  if v:sys.argv.append('--'+k.replace('_','-'))
 elif v is not None:sys.argv.extend(['--'+k.replace('_','-'),str(v)])
sys.path.insert(0,str(W));os.chdir(W);exec(compile(patched,str(actor),'exec'),{'__name__':'__main__','__file__':str(actor)})
