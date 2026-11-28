from pathlib import Path
import json,hashlib,ast,sys
P=Path(__file__).resolve().parent;OLD=P.parent/'palm-seating-transition-2026-11-22';PREV=P.parent/'palm-force-clearance-2026-11-22';run_name=sys.argv[1] if len(sys.argv)>1 else 'native_bridge_01';N=P/run_name;W=Path('/home/omen/Documents/Codex/experiments/vision_knife_pickup_guarded_approach_20261115_v52')
manifest_counts={};bad=[]
for mf in [OLD/'frozen_hashes.json',OLD/'previous_artifact_hashes.json',P.parent/'ring-support-stability-2026-11-22/final_artifact_hashes.json',OLD/'final_artifact_hashes.json',PREV/'final_artifact_hashes.json']:
 d=json.loads(mf.read_text());manifest_counts[str(mf)]=len(d)
 for f,h in d.items():
  q=Path(f);q=q if q.is_absolute() else mf.parent/q
  if hashlib.sha256(q.read_bytes()).hexdigest()!=h:bad.append(str(q))
def funcs(s):return {x.name:ast.dump(x,include_attributes=False) for x in ast.walk(ast.parse(s)) if isinstance(x,ast.FunctionDef)}
b=funcs((W/'actor_guarded_approach_v02.py').read_text());a=funcs((N/'executed_source.py').read_text());physics={f:json.loads((N/f).read_text())==json.loads((OLD/'native_pre_lift_start_01'/f).read_text()) for f in ['runtime_knife_materials.json','solver_order_audit.json']};aa=json.loads((N/'launch_args.json').read_text());bb=json.loads((OLD/'native_pre_lift_start_01/launch_args.json').read_text());argdiff=[k for k in aa.keys()|bb.keys() if aa.get(k)!=bb.get(k)]
result=dict(preservation_manifest_entries=sum(manifest_counts.values()),preservation_mismatches=bad,original_actor_functions_unchanged=all(a.get(k)==v for k,v in b.items()),runtime_physics_matches=physics,launch_argument_changes=argdiff,original_pre_lift_sequence_unchanged=(N/'executed_pre_lift_sequence.py').read_text()==(W/'sequence_tripod_preflight_v01.py').read_text().split('\n retention_command_floor=')[0],training_started=False,demonstrations_collected=False)
assert not bad and result['original_actor_functions_unchanged'] and all(physics.values()) and argdiff==['output'] and result['original_pre_lift_sequence_unchanged']
for fn in ['pre_lift_probe_result.json','native_bridge_result.json','bridge_endpoint_errors.json']:
 if (N/fn).exists():
  d=json.loads((N/fn).read_text());result[fn]={k:v for k,v in d.items() if k not in ['samples','last','plan']}
  if 'samples' in d and d['samples']:
   samples=d['samples'];result[fn]['sample_count']=len(samples);result[fn]['minimum_board_support_N']=min(x['board_support_N'] for x in samples);result[fn]['minimum_load_N']={f:min(x['loads_N'][f] for x in samples) for f in ['thumb','index','middle','ring']}
result['offline_bridge_complete']=json.loads((P/'bridge_plan.json').read_text())['complete'];(P/('VALIDATION_'+run_name+'.json')).write_text(json.dumps(result,indent=2));print(json.dumps(result,indent=2))
