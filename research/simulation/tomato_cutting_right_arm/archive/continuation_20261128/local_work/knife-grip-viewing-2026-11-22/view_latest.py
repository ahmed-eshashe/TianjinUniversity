from pathlib import Path
import json,sys,os,hashlib,datetime
P=Path(__file__).resolve().parent
BASE=P.parent/'grip-a-completion-2026-11-21/ring-supported-handover-2026-11-22'
N=BASE/'native_handover_03'
W=Path('/home/omen/Documents/Codex/experiments/vision_knife_pickup_guarded_approach_20261115_v52')
for f,h in json.loads((BASE/'final_artifact_hashes.json').read_text()).items():
 assert hashlib.sha256(Path(f).read_bytes()).hexdigest()==h,f
out=P/('view_'+datetime.datetime.now().strftime('%Y%m%d_%H%M%S'));out.mkdir()
source=(N/'executed_source.py').read_text().split(" phase='settle'\n")[0]
assert "def route(" in source
source=source.replace("AppLauncher(headless=True,enable_cameras=True,device='cpu',visualizer=['none'])","AppLauncher(headless=False,enable_cameras=True,device='cpu',visualizer=['kit'])")
source+='\n'+(P/'replay_hook.py').read_text()
source+='\nexcept BaseException:\n (out/"viewer_failure.txt").write_text(traceback.format_exc());traceback.print_exc()\nfinally:\n if sim is not None:sim.stop();sim.clear_instance()\n if app is not None:app.close()\n'
compile(source,str(W/'actor_guarded_approach_v02.py'),'exec')
settings=json.loads((N/'launch_args.json').read_text());settings['output']=str(out)
sys.argv=[str(W/'actor_guarded_approach_v02.py')]
for k,v in settings.items():
 if isinstance(v,bool):
  if v:sys.argv.append('--'+k.replace('_','-'))
 elif v is not None:sys.argv.extend(['--'+k.replace('_','-'),str(v)])
(out/'viewer_source.py').write_text(source)
(out/'manifest.json').write_text(json.dumps(dict(source_run=str(N),mode='Recorded-state replay, no physics stepping, no validation or training',preserved_manifest=str(BASE/'final_artifact_hashes.json')),indent=2))
sys.path[:0]=[str(W),str(BASE.parent/'palm-seating-transition-2026-11-22')];os.chdir(W)
exec(compile(source,str(W/'actor_guarded_approach_v02.py'),'exec'),{'__name__':'__main__','__file__':str(W/'actor_guarded_approach_v02.py'),'replay_run':N})
