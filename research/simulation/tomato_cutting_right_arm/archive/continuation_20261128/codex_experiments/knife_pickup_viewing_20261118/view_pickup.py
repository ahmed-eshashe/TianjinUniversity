from pathlib import Path
import json,sys,hashlib,datetime,os
ROOT=Path(__file__).resolve().parent
P=ROOT.parent/'vision_knife_pickup_guarded_approach_20261115_v52'
E=ROOT.parent/'vision_knife_pickup_guarded_qualification_20261115_v53'
actor=P/'actor_guarded_approach_v02.py'
contract=json.loads((E/'EVALUATION_CONTRACT.json').read_text())
for name,digest in contract['hashes'].items():
 assert hashlib.sha256(Path(name).read_bytes()).hexdigest()==digest,name
case=E/'datasets/guarded_independent01/guarded_test_short_face0_01'
assert json.loads((case/'result.json').read_text())['success']
settings=json.loads((case/'configuration.json').read_text())['args']
out=ROOT/('view_'+datetime.datetime.now().strftime('%Y%m%d_%H%M%S'))
out.mkdir()
settings['output']=str(out)
args=[str(actor)]
for k,v in settings.items():
 if isinstance(v,bool):
  if v:args.append('--'+k.replace('_','-'))
 elif v is not None:args.extend(['--'+k.replace('_','-'),str(v)])
source=actor.read_text()
changes={
 "AppLauncher(headless=True,enable_cameras=True,device='cpu',visualizer=['none'])":"AppLauncher(headless=False,enable_cameras=True,device='cpu',visualizer=['kit'])",
 "sim.step(render=False);r.update(dt);knife.update(dt);step+=1":"sim.step(render=False);r.update(dt);knife.update(dt);step+=1\n  if step % 64 == 0:sim.render()",
 " phase='settle'":" from omni.kit.viewport.utility import get_active_viewport\n viewport=get_active_viewport()\n if viewport:viewport.set_active_camera('/PickupReview/Camera')\n phase='settle'",
 " if sim is not None:sim.stop();sim.clear_instance()":" if app is not None and sim is not None:\n  print('VIEW COMPLETE: final scene held without additional physics steps; close window to exit.',flush=True)\n  while app.is_running():\n   sim.render();time.sleep(1/30)\n if sim is not None:sim.stop();sim.clear_instance()"
}
for old,new in changes.items():
 assert source.count(old)==1,old
 source=source.replace(old,new)
(out/'view_actor.py').write_text(source)
(out/'view_manifest.json').write_text(json.dumps(dict(original_actor=str(actor),sha256=hashlib.sha256(actor.read_bytes()).hexdigest(),case=str(case),changes=changes,settings=settings),indent=2))
sys.argv=args
sys.path.insert(0,str(P));os.chdir(P)
exec(compile(source,str(actor),'exec'),{'__name__':'__main__','__file__':str(actor)})
