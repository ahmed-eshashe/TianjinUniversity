from pathlib import Path
import sys,json,hashlib,ast,numpy as np
from scipy.spatial.transform import Rotation
P=Path(__file__).resolve().parent;O=P.parent/'knife-orientation-feedback-2026-11-22';B=P.parent/'native-palm-bridge-2026-11-22';OLD=P.parent/'palm-seating-transition-2026-11-22';F=P.parent/'palm-force-clearance-2026-11-22';W=Path('/home/omen/Documents/Codex/experiments/vision_knife_pickup_guarded_approach_20261115_v52');run_name=sys.argv[1] if len(sys.argv)>1 else 'native_handover_01';N=P/run_name
count=0;bad=[]
for mf in [P.parent/'restoring-response-2026-11-23/final_artifact_hashes.json',P.parent/'drift-controlled-opening-2026-11-23/final_artifact_hashes.json',P.parent/'level-wrist-opening-2026-11-22/final_artifact_hashes.json',P.parent/'open-ring-little-2026-11-22/final_artifact_hashes.json',P.parent/'ring-supported-handover-2026-11-22/final_artifact_hashes.json',OLD/'frozen_hashes.json',OLD/'previous_artifact_hashes.json',P.parent/'ring-support-stability-2026-11-22/final_artifact_hashes.json',OLD/'final_artifact_hashes.json',F/'final_artifact_hashes.json',B/'final_artifact_hashes.json',O/'final_artifact_hashes.json',P.parent/'corrected-grip-palm-path-2026-11-22/final_artifact_hashes.json']:
 d=json.loads(mf.read_text());count+=len(d)
 for f,h in d.items():
  q=Path(f);q=q if q.is_absolute() else mf.parent/q
  if hashlib.sha256(q.read_bytes()).hexdigest()!=h:bad.append(str(q))
def funcs(s):return {x.name:ast.dump(x,include_attributes=False) for x in ast.walk(ast.parse(s)) if isinstance(x,ast.FunctionDef)}
injection=(N/'isolated_tick_injection.txt').read_text();executed=(N/'executed_source.py').read_text();assert executed.count(injection)==1;a=funcs(executed.replace(injection,''));b=funcs((W/'actor_guarded_approach_v02.py').read_text());physics={f:json.loads((N/f).read_text())==json.loads((O/'orientation_prebridge_01'/f).read_text()) for f in ['runtime_knife_materials.json','solver_order_audit.json']};args=json.loads((N/'launch_args.json').read_text());prior=json.loads((O/'orientation_prebridge_01/launch_args.json').read_text());diff=[k for k in args.keys()|prior.keys() if args.get(k)!=prior.get(k)];v=dict(preservation_manifest_entries=count,preservation_mismatches=bad,baseline_actor_functions_match_after_removing_documented_override=all(a.get(k)==x for k,x in b.items()),runtime_physics_matches=physics,launch_argument_changes=diff,original_pre_lift_sequence_unchanged=(N/'executed_pre_lift_sequence.py').read_text()==(W/'sequence_tripod_preflight_v01.py').read_text().split('\n retention_command_floor=')[0],training_started=False,demonstrations_collected=False,isolated_tick_override=injection)
assert not bad and all(physics.values()) and diff==['output'] and v['baseline_actor_functions_match_after_removing_documented_override'] and v['original_pre_lift_sequence_unchanged']

v['interruption']=json.loads((N/'interruption_record.json').read_text())
current_count=0
for mf in P.glob('native_*_hashes.json'):
 for filename,digest in json.loads(mf.read_text()).items():
  assert hashlib.sha256(Path(filename).read_bytes()).hexdigest()==digest,filename
  current_count+=1
v['current_trial_files_preserved']=current_count
(P/('VALIDATION_'+run_name+'.json')).write_text(json.dumps(v,indent=2))
print(json.dumps({k:value for k,value in v.items() if k!='isolated_tick_override'},indent=2))
