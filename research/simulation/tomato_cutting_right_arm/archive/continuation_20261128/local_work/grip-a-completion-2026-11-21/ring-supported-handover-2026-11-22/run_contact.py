from pathlib import Path
import sys,json,ast,hashlib,os,shutil
P=Path(__file__).resolve().parent;O=P.parent/'knife-orientation-feedback-2026-11-22';PREVIOUS=P.parent/'corrected-grip-palm-path-2026-11-22';OLD=P.parent/'palm-seating-transition-2026-11-22';W=Path('/home/omen/Documents/Codex/experiments/vision_knife_pickup_guarded_approach_20261115_v52');out=P/sys.argv[1];assert not out.exists();assert shutil.disk_usage(P).free>1024**3
for mf in [OLD/'frozen_hashes.json',OLD/'previous_artifact_hashes.json',OLD/'final_artifact_hashes.json',P.parent/'palm-force-clearance-2026-11-22/final_artifact_hashes.json',P.parent/'native-palm-bridge-2026-11-22/final_artifact_hashes.json',O/'final_artifact_hashes.json',PREVIOUS/'final_artifact_hashes.json']:
 for f,h in json.loads(mf.read_text()).items():assert hashlib.sha256(Path(f).read_bytes()).hexdigest()==h,f
assert json.loads((P/'contact_target_replay.json').read_text())['passed'];source=(O/'orientation_prebridge_01/executed_source.py').read_text();source=source.replace(str(O/'orientation_prebridge_hook.py'),str(P/'orientation_continuous_hook.py'));needle=" capture('final')";assert source.count(needle)==1;hook=str(P/'handover_contact_hook.py');source=source.replace(needle," exec(compile(Path("+repr(hook)+").read_text(),"+repr(hook)+",'exec'),globals())\n"+needle)
def funcs(s):return {x.name:ast.dump(x,include_attributes=False) for x in ast.walk(ast.parse(s)) if isinstance(x,ast.FunctionDef)}
b=funcs((W/'actor_guarded_approach_v02.py').read_text());a=funcs(source);assert all(a.get(k)==v for k,v in b.items());args=json.loads((O/'orientation_prebridge_01/launch_args.json').read_text());args['output']=str(out);out.mkdir();(out/'executed_source.py').write_text(source);(out/'executed_orientation_continuous_hook.py').write_text((P/'orientation_continuous_hook.py').read_text());(out/'executed_contact_target.py').write_text((P/'contact_target.py').read_text());(out/'executed_handover_hook.py').write_text(Path(hook).read_text());(out/'launch_args.json').write_text(json.dumps(args,indent=2));sys.argv=[str(W/'actor_guarded_approach_v02.py')]
for k,v in args.items():
 if isinstance(v,bool):
  if v:sys.argv.append('--'+k.replace('_','-'))
 elif v is not None:sys.argv.extend(['--'+k.replace('_','-'),str(v)])
sys.path[:0]=[str(OLD),str(W)];os.chdir(W);exec(compile(source,str(W/'actor_guarded_approach_v02.py'),'exec'),{'__name__':'__main__','__file__':str(W/'actor_guarded_approach_v02.py')})
