from pathlib import Path
import sys,json,hashlib,ast,numpy as np
from scipy.spatial.transform import Rotation
P=Path(__file__).resolve().parent;B=P.parent/'native-palm-bridge-2026-11-22';OLD=P.parent/'palm-seating-transition-2026-11-22';F=P.parent/'palm-force-clearance-2026-11-22';W=Path('/home/omen/Documents/Codex/experiments/vision_knife_pickup_guarded_approach_20261115_v52');run_name=sys.argv[1] if len(sys.argv)>1 else 'orientation_01';N=P/run_name
count=0;bad=[]
for mf in [OLD/'frozen_hashes.json',OLD/'previous_artifact_hashes.json',P.parent/'ring-support-stability-2026-11-22/final_artifact_hashes.json',OLD/'final_artifact_hashes.json',F/'final_artifact_hashes.json',B/'final_artifact_hashes.json']:
 d=json.loads(mf.read_text());count+=len(d)
 for f,h in d.items():
  q=Path(f);q=q if q.is_absolute() else mf.parent/q
  if hashlib.sha256(q.read_bytes()).hexdigest()!=h:bad.append(str(q))
def funcs(s):return {x.name:ast.dump(x,include_attributes=False) for x in ast.walk(ast.parse(s)) if isinstance(x,ast.FunctionDef)}
a=funcs((N/'executed_source.py').read_text());b=funcs((W/'actor_guarded_approach_v02.py').read_text());physics={f:json.loads((N/f).read_text())==json.loads((B/'native_bridge_02'/f).read_text()) for f in ['runtime_knife_materials.json','solver_order_audit.json']};args=json.loads((N/'launch_args.json').read_text());prior=json.loads((B/'native_bridge_02/launch_args.json').read_text());diff=[k for k in args.keys()|prior.keys() if args.get(k)!=prior.get(k)];v=dict(preservation_manifest_entries=count,preservation_mismatches=bad,original_actor_functions_unchanged=all(a.get(k)==x for k,x in b.items()),physics_matches=physics,launch_argument_changes=diff,original_pre_lift_sequence_unchanged=(N/'executed_pre_lift_sequence.py').read_text()==(W/'sequence_tripod_preflight_v01.py').read_text().split('\n retention_command_floor=')[0],training_started=False,demonstrations_collected=False)
assert not bad and all(physics.values()) and diff==['output'] and v['original_actor_functions_unchanged'] and v['original_pre_lift_sequence_unchanged']
r=json.loads((N/'orientation_result.json').read_text());rows=r['samples'];v['orientation_passed']=r['passed'];v['reason']=r['reason'];v['planned_cycles']=r['planned_cycles']
if rows:
 hold=rows[-60:];streak=longest=count=0
 for row in rows:
  if not row['four_contact_support']:streak+=1;count+=1;longest=max(longest,streak)
  else:streak=0
 v['correction_metrics']=dict(duration_s=rows[-1]['elapsed_s'],final_rotation_error_rad=rows[-1]['knife_rotation_error_rad'],final_rotation_error_deg=float(np.rad2deg(rows[-1]['knife_rotation_error_rad'])),final_position_error_m=rows[-1]['knife_position_error_m'],qualified_hold_s=rows[-1]['qualified_hold_s'],minimum_finger_load_N={f:min(x['loads_N'][f] for x in rows) for f in ['thumb','index','middle','ring']},final_hold_minimum_load_N={f:min(x['loads_N'][f] for x in hold) for f in ['thumb','index','middle','ring']},minimum_board_support_N=min(x['board_support_N'] for x in rows),support_dip_windows=count,longest_support_dip_s=longest/20)
 state=r['last'];sys.path.insert(0,str(OLD));from cooked_model import Model
 m=Model()
 def matrix(p):
  t=np.eye(4);t[:3,:3]=Rotation.from_quat(p[3:]).as_matrix();t[:3,3]=p[:3];return t
 K=matrix(state['knife_pose']);H=matrix(state['hand_pose']);goal=json.loads((F/'repaired_sampled_route.json').read_text())['samples'][0]['candidate'];goalK=np.array(goal['cutting_pose']);goalrel=np.eye(4);goalrel[:3,:3]=goal['hand_rotation_in_knife'];goalrel[:3,3]=goal['hand_root_in_knife_m'];goalH=goalK@goalrel;ids=json.loads((N/'joint_names.json').read_text())['actor_indices'][7:];q=np.array(state['q'])[ids];rel=np.linalg.inv(K)@H;a=m.audit(rel[:3,:3],rel[:3,3],q);errors=dict(knife_position_m=float(np.linalg.norm(K[:3,3]-goalK[:3,3])),knife_rotation_rad=float(Rotation.from_matrix(K[:3,:3].T@goalK[:3,:3]).magnitude()),hand_position_m=float(np.linalg.norm(H[:3,3]-goalH[:3,3])),hand_rotation_rad=float(Rotation.from_matrix(H[:3,:3].T@goalH[:3,:3]).magnitude()),hand_joint_max_rad=float(max(abs(q-np.array(goal['joint_rad'])))))
 v['original_path_start_errors']=errors;v['original_path_start_pose_matches']=bool(errors['knife_position_m']<.002 and errors['knife_rotation_rad']<.02 and errors['hand_position_m']<.002 and errors['hand_rotation_rad']<.02 and errors['hand_joint_max_rad']<.01);v['palm_gap_m']=a['right_rh_hand_base_link']['handle']['distance_m'];v['native_final_candidate']=dict(cutting_pose=K.tolist(),hand_rotation_in_knife=rel[:3,:3].tolist(),hand_root_in_knife_m=rel[:3,3].tolist(),joint_rad=q.tolist())
(P/('VALIDATION_'+run_name+'.json')).write_text(json.dumps(v,indent=2));print(json.dumps({k:x for k,x in v.items() if k!='native_final_candidate'},indent=2))
