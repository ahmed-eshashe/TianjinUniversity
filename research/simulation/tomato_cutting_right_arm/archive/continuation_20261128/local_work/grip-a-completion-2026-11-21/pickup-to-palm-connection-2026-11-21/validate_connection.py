from pathlib import Path
import json,hashlib,ast
R=Path(__file__).resolve().parent;run=R/'pickup_ring_preload_48';W=Path('/home/omen/Documents/Codex/experiments/vision_knife_pickup_guarded_approach_20261115_v52');source=(W/'actor_guarded_approach_v02.py').read_text();patched=(run/'executed_source.py').read_text();hook=R/'pickup_ring_preload_hook_48.py'
needle=" exec(compile(sequence_source,str(W/sequence_name),'exec'),globals())\n capture('final')"
replacement=" exec(compile(sequence_source,str(W/sequence_name),'exec'),globals())\n control_hz_bridge=20.\n exec(compile(Path("+repr(str(hook))+").read_text(),"+repr(str(hook))+",'exec'),globals())\n capture('final')"
d=json.loads((run/'bridge_result.json').read_text());ss=d['samples'];hold=[s for s in ss if s['hold_s']>0][-60:];base=json.loads((R.parent.parent/'demonstration-pilot-run-2026-11-18/recording_pilot_medium_face0_00_on/configuration.json').read_text())['args'];new=json.loads((run/'launch_args.json').read_text());diff={k:[base.get(k),new.get(k)] for k in set(base)|set(new) if base.get(k)!=new.get(k)};pres=[]
for f in [R/'frozen_hashes.json',R.parent/'palm-first-transfer-2026-11-21/final_artifact_hashes.json']:
 hashes=json.loads(f.read_text());pres.append(dict(manifest=str(f),checked=len(hashes),changed=[p for p,h in hashes.items() if not Path(p).is_file() or hashlib.sha256(Path(p).read_bytes()).hexdigest()!=h]))
result=dict(preservation=pres,baseline_source_only_appended_hook=patched==source.replace(needle,replacement),hook_matches_executed_snapshot=hook.read_bytes()==(run/'executed_hook.py').read_bytes(),baseline_argument_differences=diff,pickup_success=d['pickup_success'],recruitment_passed=d['passed'],continuation_duration_s=d['end_sim_s']-d['continuation_start_sim_s'],support_windows=len(ss),existing_support_failed_windows=sum(not s['existing_support'] for s in ss),three_finger_final_hold_s=ss[-1]['hold_s'],final_mean_loads_N=ss[-1]['mean_loads'],final_hold_minimum_loads_N={part:min(s['mean_loads'][part] for s in hold) for part in ['thumb','index','middle','ring']},max_guarded_continuation_load_N=d['max_contact_load_N'],final_retention_displacement_m=d['last']['transfer_grip_center_slip_m'],final_retention_rotation_rad=d['last']['transfer_rotation_rad'],full_pickup_to_palm_passed=False,training=False,demonstration_collection=False)
assert result['baseline_source_only_appended_hook'] and result['hook_matches_executed_snapshot']
assert not any(x['changed'] for x in pres)
assert set(diff)<= {'output','record_demo','render'}
assert result['recruitment_passed'] and result['existing_support_failed_windows']==0 and result['three_finger_final_hold_s']>=3
(R/'VALIDATION.json').write_text(json.dumps(result,indent=2));print(json.dumps(result,indent=2))
