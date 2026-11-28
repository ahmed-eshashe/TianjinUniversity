"""Freeze three visual grip styles after component audit and live integration."""
from pathlib import Path
import json,hashlib,datetime
W=Path(__file__).resolve().parent;P=W.parent/'vision_knife_pickup_reachable_tripod_20261115_v38';V=W.parent/'vision_knife_pickup_visual_selection_20261115_v36';S=W.parent/'vision_knife_pickup_support_finger_20261115_v39'
assert not (W/'FROZEN_CANDIDATE.json').exists();parent=json.loads((P/'FROZEN_CANDIDATE.json').read_text())
for p,h in parent['hashes'].items():assert hashlib.sha256(Path(p).read_bytes()).hexdigest()==h,p
old=(P/'actor_multi_grasp_v05.py').read_text();new=(W/'actor_multi_grasp_v07.py').read_text();assert old.split(' def tick(')[0]==new.split(' def tick(')[0]
a=old.split(' def tick(')[1].split(' def route(')[0];b=new.split(' def tick(')[1].split(' def route(')[0].replace("if phase in ['load_transfer','lift','hold'] and 'transfer_reference'","if phase in ['load_transfer','lift'] and 'transfer_reference'");assert a==b
comp=json.loads((W/'reports/shape_component_audit.json').read_text());assert comp['all_correct'] and len(comp['rows'])==8
assert comp['checkpoint_sha256']==hashlib.sha256((W/'learned_models/supported_selector_v02/best.pt').read_bytes()).hexdigest()
rows=json.loads((W/'datasets/shape_integration_validation01/results.json').read_text());assert len(rows)==3 and all(r['success'] and not r['teacher'] and r['split']=='validation' for r in rows)
contracts=[];profiles=set();evidence=[]
for row in rows:
 p=W/'datasets/shape_integration_validation01'/row['id'];cfg=json.loads((p/'configuration.json').read_text());r=json.loads((p/'result.json').read_text());sel=json.loads((p/'grasp_profile_selection.json').read_text());pred=json.loads((p/'visual_prediction.json').read_text());chosen=json.loads((p/'selected_execution_configuration.json').read_text());profile=sel['profile'];profiles.add(profile)
 assert (W/'actor_multi_grasp_v07.py').read_bytes()==(p/'source.py').read_bytes();assert sel['confidence']>=.95 and not sel['external_family_or_rest_pose_input'] and sel['checkpoint_sha256']==comp['checkpoint_sha256']
 assert (W/'focused_grasp_selector_v02.py').read_bytes()==(p/'focused_grasp_selector_v02.py').read_bytes();assert pred['accepted'] and not pred['ground_truth_pose_input'] and pred['checkpoint_sha256']==hashlib.sha256((W/'policies/grasp_vision_v02_expanded/best.pt').read_bytes()).hexdigest()
 assert (W/chosen['sequence']).read_bytes()==(p/'selected_sequence.py').read_bytes()
 if profile in ['legacy','wide_support']:
  source={'legacy':'controller_legacy_v17.py','wide_support':'controller_wide_v18.py'}[profile];assert (W/source).read_bytes()==(p/'selected_controller.py').read_bytes()
 if profile=='wide_support':assert json.loads((p/'support_finger_before_lift.json').read_text())['dwell_s']>=.35
 assert json.loads((p/'reset_audit.json').read_text())['one_pose_write_at_episode_reset_only'];assert r['success'] and r['last']['phase']=='hold' and r['last']['hold_s']>=3. and r['last']['support_N']<.05 and r['last']['minimum_tool_height_m']>.003 and r['maximum_contact_load_N']<=50
 contracts.append({k:cfg['args'][k] for k in parent['execution_contract']});evidence += [p/n for n in ['source.py','configuration.json','visual_prediction.json','result.json','grasp_profile_selection.json','selected_execution_configuration.json','selected_sequence.py','reset_audit.json']]
assert profiles=={'legacy','wide_support','tripod_medium'} and all(c==contracts[0] for c in contracts)
for k,v in contracts[0].items():
 if k not in ['grasp','neutral_start']:assert v==parent['execution_contract'][k],(k,v)
fresh=json.loads((W/'fresh_test_manifest_v04.json').read_text());assert len(fresh['episodes'])==14;prior=[]
for f in [P/'generalization_curriculum_v01.json',V/'generalization_curriculum_v01.json',V/'prior_curriculum_preserved.json',S/'fresh_test_manifest_v03.json']:prior += json.loads(f.read_text())['episodes']
def placement(e):return tuple(e[k] for k in ['family','rest_roll_deg','dx','dy','yaw_deg'])
assert not ({placement(e) for e in fresh['episodes']} & {placement(e) for e in prior})
for e in fresh['episodes']:assert not list((W/'datasets').glob('*/'+e['id']))
m=json.loads((W/'generalization_curriculum_v01.json').read_text());m['episodes']=[e for e in m['episodes'] if e['split']!='test']+fresh['episodes'];(W/'generalization_curriculum_v01.json').write_text(json.dumps(m,indent=2))
order=['shape_test_wide_face180_00','shape_test_wide_face180_01','shape_test_novel_face0_00','shape_test_novel_face180_00','shape_test_medium_face0_00','shape_test_medium_face0_01','shape_test_medium_face180_00','shape_test_medium_face180_01','shape_test_short_face0_00','shape_test_short_face0_01','shape_test_short_face180_00','shape_test_short_face180_01','shape_test_wide_face0_00','shape_test_wide_face0_01'];assert set(order)=={e['id'] for e in fresh['episodes']}
(W/'evaluation_order.json').write_text(json.dumps(dict(order=order,reason='Predeclared before test images or outcomes: previous failure class and unseen knife first; same fourteen cases and criteria.'),indent=2))
paths=[p for p in W.iterdir() if p.suffix in ['.py','.json','.usda'] and p.name not in ['STATUS.json','FROZEN_CANDIDATE.json','update_progress.py','finalize_evaluation_report.py']]
paths += [W/'reports'/n for n in ['shape_component_audit.json','neutral_start.json','pinch_geometry02.json']]+[P/'FROZEN_CANDIDATE.json']+evidence
for row in comp['rows']:
 p=Path(row['path']);paths += [p/n for n in ['result.json','configuration.json','visual_prediction.json','trajectory.json','selected_sequence.py']]
 if (p/'selected_controller.py').exists():paths.append(p/'selected_controller.py')
paths += list((W/'learned_models/supported_selector_v02').iterdir())
hashes={**parent['hashes'],**{str(p.resolve()):hashlib.sha256(p.read_bytes()).hexdigest() for p in paths}}
f=dict(created=datetime.datetime.now().astimezone().isoformat(),script=str(W/'actor_multi_grasp_v07.py'),checkpoint=str((W/'policies/grasp_vision_v02_expanded/best.pt').resolve()),execution_override=str(W/'tripod_override_v07.json'),execution_contract=contracts[0],hashes=hashes,test_gate=fresh['proposed_test_gate'],evaluation_order=order,scope='Three new live integration tests (one per visual grip style), plus audited existing mechanics for eight development episodes. Component evidence is not new native testing. Four related knife models, two flat faces, bounded board region.',parent_freeze=str(P/'FROZEN_CANDIDATE.json'),new_integration_rows=rows,component_audit=str(W/'reports/shape_component_audit.json'),old_test_images_used_for_training_or_fitting=False,hold_guard_extended_without_relaxing_limits=True)
(W/'FROZEN_CANDIDATE.json').write_text(json.dumps(f,indent=2));print('Three-style candidate frozen; new independent evaluation may begin.')
