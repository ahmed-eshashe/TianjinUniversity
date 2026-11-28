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
for fn in ['pre_lift_probe_result.json','orientation_result.json','pressure_hold_result.json']:
 if (N/fn).exists():
  r=json.loads((N/fn).read_text());v[fn]={k:r[k] for k in ['passed','reason']};rows=r['samples']
  if rows:
   v[fn]['samples']=len(rows);v[fn]['minimum_board_support_N']=min(x['board_support_N'] for x in rows);v[fn]['minimum_load_N']={f:min(x['loads_N'][f] for x in rows) for f in ['thumb','index','middle','ring']}
   if fn=='pressure_hold_result.json':v[fn]['last_sample']=rows[-1]
r=json.loads((N/'pressure_hold_result.json').read_text());s=r['last'];sys.path.insert(0,str(OLD));from cooked_model import Model
m=Model();names=json.loads((N/'joint_names.json').read_text());hand=np.array(s['q'])[names['actor_indices'][7:]]
def matrix(p):
 t=np.eye(4);t[:3,:3]=Rotation.from_quat(p[3:]).as_matrix();t[:3,3]=p[:3];return t
K=matrix(s['knife_pose']);H=matrix(s['hand_pose']);rel=np.linalg.inv(K)@H;v['final_palm_gap_m']=m.audit(rel[:3,:3],rel[:3,3],hand)['right_rh_hand_base_link']['handle']['distance_m'];v['palm_contact_load_N']=sum(ct['force_N'] for ct in s['contacts'] if ct['part']=='palm');v['native_final_candidate']=dict(cutting_pose=K.tolist(),hand_rotation_in_knife=rel[:3,:3].tolist(),hand_root_in_knife_m=rel[:3,3].tolist(),joint_rad=hand.tolist());start=json.loads((N/'palm_measured_start.json').read_text()) if (N/'palm_measured_start.json').exists() else None
if start:
 startrel=np.linalg.inv(matrix(start['knife_pose']))@matrix(start['hand_pose']);startq=np.array(start['q'])[names['actor_indices'][7:]];v['start_palm_gap_m']=m.audit(startrel[:3,:3],startrel[:3,3],startq)['right_rh_hand_base_link']['handle']['distance_m'];v['actual_inward_m']=v['start_palm_gap_m']-v['final_palm_gap_m'];v['inward_pilot_qualified']=bool(r['passed'] and v['actual_inward_m']>=.0005)
if (N/'handover_command_check.json').exists():v['handover_command_check']=json.loads((N/'handover_command_check.json').read_text())
if (N/'live_goal_checks.jsonl').exists():
 checks=[json.loads(x) for x in (N/'live_goal_checks.jsonl').read_text().splitlines()];v['online_goal_checks']=len(checks);v['online_goal_checks_passed']=sum(x['passed'] for x in checks)
(P/('VALIDATION_'+run_name+'.json')).write_text(json.dumps(v,indent=2));print(json.dumps({k:x for k,x in v.items() if k!='native_final_candidate'},indent=2))
