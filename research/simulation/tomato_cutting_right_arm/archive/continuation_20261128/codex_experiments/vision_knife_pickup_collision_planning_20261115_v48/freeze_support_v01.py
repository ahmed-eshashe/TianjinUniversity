"""Freeze third-finger retention only after fresh development checks."""
from pathlib import Path
import json,hashlib,datetime
W=Path(__file__).resolve().parent;P=W.parent/'vision_knife_pickup_reachable_tripod_20261115_v38';V=W.parent/'vision_knife_pickup_visual_selection_20261115_v36'
assert not (W/'FROZEN_CANDIDATE.json').exists();parent=json.loads((P/'FROZEN_CANDIDATE.json').read_text())
for p,h in parent['hashes'].items():assert hashlib.sha256(Path(p).read_bytes()).hexdigest()==h,p
current=(W/'actor_multi_grasp_v06.py').read_text();restored=current.replace('controller_legacy_v16.py','controller_legacy_v15.py').replace('sequence_legacy_v03.py','sequence_legacy_v02.py');assert restored==(P/'actor_multi_grasp_v05.py').read_text()
unchanged=['sequence_medium_v01.py','visual_tripod_v03.py','visual_grasp_v02.py','grasp_vision_v02.py','focused_grasp_selector.py','grasp_candidate_v09.json','grasp_candidate_v10.json','reachable_tripod_calibration_v01.json','contact_budget.py','pickup_criteria.json','scene_config.json','head_camera_readiness.py','learned_models/focused_selector_v01/best.pt']
for n in unchanged:assert (W/n).read_bytes()==(P/n).read_bytes(),n
inherited=[V/'datasets/focused_validation01'/i for i in ['validation_medium_face0_01','validation_medium_face180_00']]+[P/'datasets/reachable_tripod_development01'/i for i in ['validation_medium_face0_00','validation_medium_face180_01']]
for p in inherited:
 assert json.loads((p/'result.json').read_text())['success'];assert json.loads((p/'grasp_profile_selection.json').read_text())['profile']=='tripod_medium'
rows=[];contracts=[];evidence=[]
for tag in ['support_development01','support_short_development01']:
 for row in json.loads((W/'datasets'/tag/'results.json').read_text()):rows.append({**row,'tag':tag})
assert len(rows)==4 and all(r['success'] and r['split']=='validation' and not r['teacher'] for r in rows)
assert {(r['family'],r['face']) for r in rows}=={(f,t) for f in ['short','wide'] for t in [0,180]}
for row in rows:
 p=W/'datasets'/row['tag']/row['id'];cfg=json.loads((p/'configuration.json').read_text());result=json.loads((p/'result.json').read_text());sel=json.loads((p/'grasp_profile_selection.json').read_text());pred=json.loads((p/'visual_prediction.json').read_text())
 assert (W/'actor_multi_grasp_v06.py').read_bytes()==(p/'source.py').read_bytes();assert sel['profile']=='legacy' and sel['confidence']>=.95 and not sel['external_family_or_rest_pose_input']
 assert (W/'controller_legacy_v16.py').read_bytes()==(p/'selected_controller.py').read_bytes();assert (W/'sequence_legacy_v03.py').read_bytes()==(p/'selected_sequence.py').read_bytes()
 assert pred['accepted'] and not pred['ground_truth_pose_input'];assert json.loads((p/'support_finger_before_lift.json').read_text())['dwell_s']>=.35
 assert json.loads((p/'retention_floor.json').read_text())['retained_hand_indices']==[1,2,3];assert json.loads((p/'reset_audit.json').read_text())['one_pose_write_at_episode_reset_only']
 assert result['success'] and result['last']['phase']=='hold' and result['last']['hold_s']>=3. and result['last']['support_N']<.05 and result['last']['minimum_tool_height_m']>.003 and result['maximum_contact_load_N']<=50
 contracts.append({k:cfg['args'][k] for k in parent['execution_contract']});evidence += [p/n for n in ['source.py','configuration.json','visual_prediction.json','result.json','grasp_profile_selection.json','selected_execution_configuration.json','selected_controller.py','selected_sequence.py','support_finger_before_lift.json','retention_floor.json','reset_audit.json']]
assert all(c==contracts[0] for c in contracts)
for k,v in contracts[0].items():
 if k not in ['grasp','neutral_start']:assert v==parent['execution_contract'][k],(k,v)
fresh=json.loads((W/'fresh_test_manifest_v03.json').read_text());assert len(fresh['episodes'])==14;prior=[]
for f in [P/'generalization_curriculum_v01.json',V/'generalization_curriculum_v01.json',V/'prior_curriculum_preserved.json']:prior += json.loads(f.read_text())['episodes']
def placement(e):return tuple(e[k] for k in ['family','rest_roll_deg','dx','dy','yaw_deg'])
assert not ({placement(e) for e in fresh['episodes']} & {placement(e) for e in prior})
for e in fresh['episodes']:assert not list((W/'datasets').glob('*/'+e['id']))
m=json.loads((W/'generalization_curriculum_v01.json').read_text());m['episodes']=[e for e in m['episodes'] if e['split']!='test']+fresh['episodes'];(W/'generalization_curriculum_v01.json').write_text(json.dumps(m,indent=2))
order=['support_test_wide_face180_00','support_test_wide_face180_01','support_test_novel_face0_00','support_test_novel_face180_00','support_test_medium_face0_00','support_test_medium_face0_01','support_test_medium_face180_00','support_test_medium_face180_01','support_test_short_face0_00','support_test_short_face0_01','support_test_short_face180_00','support_test_short_face180_01','support_test_wide_face0_00','support_test_wide_face0_01']
assert set(order)=={e['id'] for e in fresh['episodes']}
(W/'evaluation_order.json').write_text(json.dumps(dict(order=order,reason='Predeclared before test images or outcomes: check previous failure class and unseen knife before easier known cases. Same fourteen placements and acceptance criteria.'),indent=2))
paths=[p for p in W.iterdir() if p.suffix in ['.py','.json','.usda'] and p.name not in ['STATUS.json','FROZEN_CANDIDATE.json','update_progress.py','finalize_evaluation_report.py']]
paths += [W/'reports'/n for n in ['neutral_start.json','pinch_geometry02.json']]+[W/'learned_models/focused_selector_v01/best.pt',P/'FROZEN_CANDIDATE.json']+evidence
hashes={**parent['hashes'],**{str(p.resolve()):hashlib.sha256(p.read_bytes()).hexdigest() for p in paths}}
f=dict(created=datetime.datetime.now().astimezone().isoformat(),script=str(W/'actor_multi_grasp_v06.py'),checkpoint=str((W/'policies/grasp_vision_v02_expanded/best.pt').resolve()),execution_override=str(W/'tripod_override_v06.json'),execution_contract=contracts[0],hashes=hashes,test_gate=fresh['proposed_test_gate'],scope='Four new short/wide development tests; four medium development tests inherited only through byte-identical unchanged branches. No extra inherited runs claimed. Four related knife variants, two flat resting faces, bounded board region.',parent_freeze=str(P/'FROZEN_CANDIDATE.json'),evaluation_order=order,new_development_rows=rows,inherited_native_results=[str(p/'result.json') for p in inherited],old_test_images_used_for_training_or_fitting=False)
(W/'FROZEN_CANDIDATE.json').write_text(json.dumps(f,indent=2));print('Frozen support-finger candidate with 14 new independent placements.')
