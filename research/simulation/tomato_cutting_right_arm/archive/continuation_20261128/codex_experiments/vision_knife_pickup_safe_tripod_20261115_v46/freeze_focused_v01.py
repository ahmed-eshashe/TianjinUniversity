"""Freeze an image-only candidate after validation, before independent tests."""
from pathlib import Path
import argparse,json,hashlib,datetime
W=Path(__file__).resolve().parent
a=argparse.ArgumentParser();a.add_argument('--script',required=True);a.add_argument('--checkpoint',type=Path,required=True);a.add_argument('--validation-tag',required=True,nargs='+');a.add_argument('--image-report',type=Path,required=True);a.add_argument('--ablation',type=Path,required=True);a.add_argument('--override',type=Path);args=a.parse_args()
assert not (W/'FROZEN_CANDIDATE.json').exists(),'Preserve previous freeze'
manifest=json.loads((W/'generalization_curriculum_v01.json').read_text());episodes={x['id']:x for x in manifest['episodes']}
rows=[]
for tag in args.validation_tag:
 for row in json.loads((W/'datasets'/tag/'results.json').read_text()):rows.append({**row,'tag':tag})
assert len(rows)==6 and all(x['success'] and not x['teacher'] and x['split']=='validation' for x in rows),rows
assert {(x['family'],x['face']) for x in rows}=={(f,face) for f in ['short','wide','medium'] for face in [0,180]}
contract_keys=['physics_hz','solver','velocity_iterations','hand_damping','control_hz','close_seconds','balance_timeout','lift','lift_seconds','hold_seconds','finger_extra_flex','thumb_effort','finger_effort','goal_force','thumb_force','grasp','neutral_start'];contracts=[]
for row in rows:
 p=W/'datasets'/row['tag']/row['id'];configuration=json.loads((p/'configuration.json').read_text());c=configuration['args']
 assert configuration['source_hash']==hashlib.sha256((W/args.script).read_bytes()).hexdigest()==hashlib.sha256((p/'source.py').read_bytes()).hexdigest()
 prediction=json.loads((p/'visual_prediction.json').read_text());assert prediction['accepted'] and not prediction['ground_truth_pose_input']
 assert prediction['checkpoint_sha256']==hashlib.sha256(args.checkpoint.read_bytes()).hexdigest() and c['visual_checkpoint']==str(args.checkpoint.resolve())
 assert not c['teacher_target'] and c['teacher_along_shift']==0. and c['teacher_wrist_yaw_deg']==0.;contracts.append({k:c[k] for k in contract_keys})
 selection=json.loads((p/'grasp_profile_selection.json').read_text());assert (W/'focused_grasp_selector.py').read_bytes()==(p/'focused_grasp_selector.py').read_bytes();assert selection['external_family_or_rest_pose_input'] is False and selection['confidence']>=.95
 chosen=json.loads((p/'selected_execution_configuration.json').read_text());assert chosen['profile']==selection['profile']
 seq=W/chosen['sequence'];assert seq.read_bytes()==(p/'selected_sequence.py').read_bytes()
 if selection['profile']=='legacy':assert (W/'controller_legacy_v15.py').read_bytes()==(p/'selected_controller.py').read_bytes()
 result=json.loads((p/'result.json').read_text());assert result['success'] and result['last']['phase']=='hold' and result['last']['hold_s']>=3.
 assert result['maximum_contact_load_N']<=50 and result['last']['support_N']<.05 and result['last']['minimum_tool_height_m']>.003
 assert json.loads((p/'reset_audit.json').read_text())['one_pose_write_at_episode_reset_only']

assert all(c==contracts[0] for c in contracts),'Validation execution settings differ'
im=json.loads(args.image_report.read_text());assert im['blank_image_rejected'] and im['checkpoint']==str(args.checkpoint.resolve()) and im['checkpoint_sha256']==hashlib.sha256(args.checkpoint.read_bytes()).hexdigest()
assert not json.loads((args.ablation/'visual_prediction.json').read_text())['accepted']
assert 'Visual grasp rejected before approach' in (args.ablation/'failure.txt').read_text()
assert all(x['phase']=='settle' for x in json.loads((args.ablation/'trajectory.json').read_text()))
for ep in episodes.values():
 if ep['split']=='test':assert not list((W/'datasets').glob('*/'+ep['id'])),'Independent test already consumed'
paths=[W/args.script,args.checkpoint.resolve(),W/'run_curriculum_v33.py',W/'generalization_curriculum_v01.json',W/'visual_grasp_v02.py',W/'grasp_vision_v02.py',W/'vision_policy.py',W/'grasp_calibration_v02.json',W/'hybrid_calibration_v01.json',W/'pickup_criteria.json',W/'contact_budget.py',W/'scene_config.json',W/'reports/pinch_geometry02.json',W/'reports/neutral_start.json',W/'grasp_targets_v02_candidate.json']
paths += [W/n for n in ['visual_tripod_v03.py','tripod_visual_calibration_v03.json','grasp_candidate_v09.json','focused_grasp_selector.py','learned_models/focused_selector_v01/best.pt','controller_legacy_v15.py','sequence_legacy_v02.py','sequence_medium_v01.py','sequence_guarded_v01.py']]
paths += [Path('/home/omen/teamwork_projects/tomato_cutting_right_arm')/n for n in ['scripts/reach_kinematics.py','rl/plan_contact_seating.py']]
paths += [W/'train_focused_selector.py', W/'learned_models/focused_selector_v01/training_source.py', W/'learned_models/focused_selector_v01/history.json', W/'learned_models/focused_selector_v01/validation.json']
if args.override:paths.append(args.override.resolve())
if 'head_camera_readiness' in (W/args.script).read_text():paths.append(W/'head_camera_readiness.py')
if 'visual_grasp_v06' in (W/args.script).read_text():paths += [W/'visual_grasp_v06.py',W/'grasp_selector_v01.py']
import torch
selector=torch.load(W/'learned_models/focused_selector_v01/best.pt',map_location='cpu',weights_only=False);assert selector['test_images_consumed']==0;selector_data=Path(selector['data']);assert hashlib.sha256((selector_data/'labels.npz').read_bytes()).hexdigest()==selector['data_sha256'];paths += [selector_data/'labels.npz',selector_data/'metadata.json']
trained=torch.load(args.checkpoint,map_location='cpu',weights_only=False);data=Path(trained['data']);meta=data/'metadata.json';labels=data/'labels.npz';assert hashlib.sha256(labels.read_bytes()).hexdigest()==trained['data_sha256'];paths += [meta,labels,Path(json.loads(meta.read_text())['targets'])]
if 'base_checkpoint' in trained:
 base=Path(trained['base_checkpoint']);assert hashlib.sha256(base.read_bytes()).hexdigest()==trained['base_sha256'];base_saved=torch.load(base,map_location='cpu',weights_only=False);base_data=Path(base_saved['data']);base_labels=base_data/'labels.npz';base_meta=base_data/'metadata.json';assert hashlib.sha256(base_labels.read_bytes()).hexdigest()==base_saved['data_sha256'];paths += [base,base_labels,base_meta,Path(json.loads(base_meta.read_text())['targets'])]

paths += sorted(set(Path(ep['scene']) for ep in episodes.values()))
hashes={str(p.resolve()):hashlib.sha256(p.read_bytes()).hexdigest() for p in paths}
frozen=dict(created=datetime.datetime.now().astimezone().isoformat(),script=str((W/args.script).resolve()),checkpoint=str(args.checkpoint.resolve()),validation_tag=args.validation_tag,image_report=str(args.image_report.resolve()),ablation=str(args.ablation.resolve()),hashes=hashes,execution_contract=contracts[0],execution_override=str(args.override.resolve()) if args.override else None,test_gate=manifest['proposed_test_gate'],scope=manifest['scope'])
(W/'FROZEN_CANDIDATE.json').write_text(json.dumps(frozen,indent=2));print('Candidate frozen; independent evaluation may start.')
