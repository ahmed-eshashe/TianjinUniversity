from pathlib import Path
import ast,json,hashlib,datetime
W=Path(__file__).resolve().parent;P=W.parent/'vision_knife_pickup_contact_order_20261115_v42';assert not (W/'FROZEN_CANDIDATE.json').exists()
old=json.loads((P/'FROZEN_CANDIDATE.json').read_text());rows=[]
for tag in ['safe_tripod_validation02','safe_tripod_validation03']:rows+=json.loads((W/'datasets'/tag/'results.json').read_text())
assert len(rows)==6 and all(r['success'] for r in rows)
assert {(r['family'],r['face']) for r in rows}=={(f,s) for f in ['short','medium','wide'] for s in [0,180]}
for filename,sha in old['hashes'].items():assert hashlib.sha256(Path(filename).read_bytes()).hexdigest()==sha,filename
paths=[p for p in W.iterdir() if p.is_file() and p.suffix in ['.py','.json','.usda'] and p.name not in ['STATUS.json','FROZEN_CANDIDATE.json','update_active_progress.py']]+list((W/'reports').glob('*.json'))
for p in W.glob('*.py'):ast.parse(p.read_text())
hashes={**old['hashes'],**{str(p):hashlib.sha256(p.read_bytes()).hexdigest() for p in paths}}
execution={**old['execution_contract'],'grasp':str(W/'grasp_candidate_v09.json'),'neutral_start':str(W/'reports/neutral_start.json')}
for tag in ['safe_tripod_validation02','safe_tripod_validation03']:
 for r in json.loads((W/'datasets'/tag/'results.json').read_text()):
  p=W/'datasets'/tag/r['id'];a=json.loads((p/'configuration.json').read_text())['args'];assert all(a[k]==v for k,v in execution.items()),r['id'];assert (p/'source.py').read_bytes()==(W/'actor_safe_tripod_v02.py').read_bytes()
x=dict(created=datetime.datetime.now().astimezone().isoformat(),script=str(W/'actor_safe_tripod_v02.py'),checkpoint=old['checkpoint'],execution_override=str(W/'safe_tripod_override_v01.json'),execution_contract=execution,hashes=hashes,live_development_rows=rows,scope='Six native development groups;fresh12-case reachable-subset qualification still required',physical_parameters_unchanged=True,controller_changes=['Image-selected short/medium shared-handle full tripod','Maintain positive elbow planning branch with neutral seed','At most4mmimage-target height correction for1.5mmminimum known-board preshape clearance'],test_images_used_for_training_or_grasp_fitting=False,prior_failures_preserved=True,parent_candidate=str(P/'FROZEN_CANDIDATE.json'),no_attachment=True)
(W/'FROZEN_CANDIDATE.json').write_text(json.dumps(x,indent=2)+'\n');print(json.dumps(dict(ready=True,development=6,hashes=len(hashes))))
