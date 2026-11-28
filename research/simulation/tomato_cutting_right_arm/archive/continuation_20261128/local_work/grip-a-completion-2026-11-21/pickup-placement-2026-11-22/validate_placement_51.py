"""Measure native outcome separately from offline candidate screening."""
import json,hashlib,ast,numpy as np
from pathlib import Path
from scipy.spatial.transform import Rotation
from cooked_model import Model,R,W
run=R/'pickup_placement_51';old=R.parent/'pickup-to-palm-connection-2026-11-21/pickup_ring_preload_48';m=Model()
def metrics(folder,name):
 p=json.loads((folder/name).read_text());s=p.get('last',p);T=np.linalg.inv(np.array(s['relative_tool']));ids=json.loads((folder/'joint_names.json').read_text())['actor_indices'];q=np.array(s['q'])[ids[7:]];g=m.audit(T[:3,:3],T[:3,3],q);return dict(palm_gap_m=g['right_rh_hand_base_link']['handle']['distance_m'],blade_gap_m=min(x['blade_gap_m'] for x in g.values()),instantaneous_loads_N=s['loads'],palm_instantaneous_force_N=sum(c['force_N'] for c in s['contacts'] if c['part']=='palm'),retention_displacement_m=s.get('transfer_grip_center_slip_m'),retention_rotation_rad=s.get('transfer_rotation_rad'),hand_q=q.tolist())
result=dict(training=False,demonstration_collection=False,measurements={},preservation=[])
for milestone in ['balanced_before_lift.json','pickup_result.json','bridge_result.json']:
 if (run/milestone).exists():result['measurements'][milestone]=dict(current=metrics(run,milestone),baseline=metrics(old,milestone))
for f in [R/'frozen_hashes.json',R.parent/'pickup-to-palm-connection-2026-11-21/final_artifact_hashes.json',R.parent/'palm-first-transfer-2026-11-21/final_artifact_hashes.json']:
 d=json.loads(f.read_text());result['preservation'].append(dict(manifest=str(f),checked=len(d),changed=[p for p,h in d.items() if not Path(p).is_file() or hashlib.sha256(Path(p).read_bytes()).hexdigest()!=h]))
base=(W/'actor_guarded_approach_v02.py').read_text();executed=(run/'executed_source.py').read_text();bf={n.name:ast.dump(n) for n in ast.walk(ast.parse(base)) if isinstance(n,ast.FunctionDef)};ef={n.name:ast.dump(n) for n in ast.walk(ast.parse(executed)) if isinstance(n,ast.FunctionDef)};result['all_original_actor_functions_unchanged']=all(ef.get(k)==v for k,v in bf.items());result['original_sequence_unchanged']=(run/'selected_sequence.py').read_bytes()==(W/'sequence_tripod_preflight_v01.py').read_bytes();result['pickup_success']=json.loads((run/'result.json').read_text())['success'] if (run/'result.json').exists() else False;result['failure']=(run/'failure.txt').read_text() if (run/'failure.txt').exists() else None
if (run/'bridge_result.json').exists():
 b=json.loads((run/'bridge_result.json').read_text());result.update(ring_recruitment_passed=b['passed'],ring_recruitment_reason=b['reason'],original_support_failed_samples=sum(not s['existing_support'] for s in b['samples']),final_mean_loads_N=b['samples'][-1]['mean_loads'] if b['samples'] else None)
result['baseline_argument_changes']={k:v for k,v in json.loads((run/'launch_args.json').read_text()).items() if v!=json.loads((old/'launch_args.json').read_text()).get(k)}
assert result['all_original_actor_functions_unchanged'] and result['original_sequence_unchanged'] and not any(x['changed'] for x in result['preservation'])
(R/'VALIDATION_51.json').write_text(json.dumps(result,indent=2));print(json.dumps(result,indent=2))
