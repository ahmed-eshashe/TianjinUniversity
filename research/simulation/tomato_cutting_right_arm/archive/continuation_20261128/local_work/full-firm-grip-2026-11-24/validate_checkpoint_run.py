from pathlib import Path
import json,sys,ast,hashlib
P=Path(__file__).resolve().parent;N=P/sys.argv[1];S=P/'native_recruitment_10';W=Path('/home/omen/Documents/Codex/experiments/vision_knife_pickup_guarded_approach_20261115_v52')
def funcs(x):return {n.name:ast.dump(n,include_attributes=False) for n in ast.walk(ast.parse(x)) if isinstance(n,ast.FunctionDef)}
a=funcs((N/'executed_source.py').read_text().replace((N/'isolated_tick_injection.txt').read_text(),''));actor_unchanged=all(a[k]==v for k,v in funcs((W/'actor_guarded_approach_v02.py').read_text()).items());physics={f:json.loads((N/f).read_text())==json.loads((S/f).read_text()) for f in ['runtime_knife_materials.json','solver_order_audit.json']};args=json.loads((N/'launch_args.json').read_text());prior=json.loads((S/'launch_args.json').read_text());diff=[k for k in args if args[k]!=prior[k]];mismatches=[]
for mf in [P/'native_recruitment_10_hashes.json',P/'native_inward_01_hashes.json',P.parent/'open-finger-approach-2026-11-24/baseline_hashes.json']:
 for name,h in json.loads(mf.read_text()).items():
  if hashlib.sha256(Path(name).read_bytes()).hexdigest()!=h:mismatches.append(name)
r=json.loads((N/'checkpoint_hold_result.json').read_text());report=dict(original_actor_functions_unchanged=actor_unchanged,runtime_physics_matches=physics,launch_argument_changes=diff,preservation_mismatches=mismatches,reconstructed_hold_passed=r['passed'],hold_reason=r['reason'],cold_initialization_declared=True,end_to_end_pickup_qualified=False,firm_grip_qualified=False,training_started=False)
if (N/'reconstruction_pose_audit.json').exists():report['initial_pose_check']=json.loads((N/'reconstruction_pose_audit.json').read_text())
if (N/'inward_result.json').exists():
 inward=json.loads((N/'inward_result.json').read_text());report.update(inward_passed=inward['passed'],inward_reason=inward['reason'],checkpoints=inward['checkpoints'])
(P/('VALIDATION_'+N.name+'.json')).write_text(json.dumps(report,indent=2));print(json.dumps(report,indent=2));assert actor_unchanged and all(physics.values()) and diff==['output'] and not mismatches and not args.get('record_demo') and not args.get('policy')
