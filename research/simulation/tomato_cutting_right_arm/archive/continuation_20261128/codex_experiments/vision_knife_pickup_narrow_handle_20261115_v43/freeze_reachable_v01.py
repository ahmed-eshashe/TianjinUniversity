"""Freeze validated alternate grasp plus inherited unchanged execution branches."""
from pathlib import Path
import hashlib,json,datetime
W=Path(__file__).resolve().parent;P=W.parent/'vision_knife_pickup_visual_selection_20261115_v36'
assert not (W/'FROZEN_CANDIDATE.json').exists()
parent=json.loads((P/'FROZEN_CANDIDATE.json').read_text())
for p,h in parent['hashes'].items():assert hashlib.sha256(Path(p).read_bytes()).hexdigest()==h,p
audit=json.loads((W/'reports/inherited_branch_audit.json').read_text());assert audit['source_equivalence_after_removing_new_branch'] and len(audit['rows'])==6 and all(not r['alternative_branch_entered'] and r['parent_native_success'] for r in audit['rows'])
rows=json.loads((W/'datasets/reachable_tripod_development01/results.json').read_text());assert len(rows)==2 and all(r['success'] and r['split']=='validation' and not r['teacher'] for r in rows)
contracts=[];new_evidence=[]
for row in rows:
 p=W/'datasets/reachable_tripod_development01'/row['id'];cfg=json.loads((p/'configuration.json').read_text());result=json.loads((p/'result.json').read_text());selection=json.loads((p/'grasp_profile_selection.json').read_text());pred=json.loads((p/'visual_prediction.json').read_text())
 assert (W/'actor_multi_grasp_v05.py').read_bytes()==(p/'source.py').read_bytes()
 assert selection['grasp_variant']=='reachable_tripod_v10' and selection['confidence']>=.95 and not selection['external_family_or_rest_pose_input']
 assert pred['accepted'] and not pred['ground_truth_pose_input'] and pred['checkpoint_sha256']==hashlib.sha256((W/'policies/grasp_vision_v02_expanded/best.pt').read_bytes()).hexdigest()
 assert result['success'] and result['last']['phase']=='hold' and result['last']['hold_s']>=3. and result['last']['support_N']<.05 and result['last']['minimum_tool_height_m']>.003 and result['maximum_contact_load_N']<=50
 assert (p/'selected_sequence.py').read_bytes()==(W/'sequence_medium_v01.py').read_bytes();assert json.loads((p/'reset_audit.json').read_text())['one_pose_write_at_episode_reset_only']
 contracts.append({k:cfg['args'][k] for k in parent['execution_contract']})
 new_evidence.extend(p/n for n in ['configuration.json','result.json','visual_prediction.json','grasp_profile_selection.json','selected_execution_configuration.json','alternative_visual_target.json','reset_audit.json'])
assert contracts[0]==contracts[1]
for k,v in contracts[0].items():
 if k not in ['grasp','neutral_start']:assert v==parent['execution_contract'][k],(k,v)
manifest=json.loads((W/'generalization_curriculum_v01.json').read_text());fresh=json.loads((W/'fresh_test_manifest_v02.json').read_text());assert len(fresh['episodes'])==14
prior=[]
for f in [P/'generalization_curriculum_v01.json',P/'prior_curriculum_preserved.json']:
 prior+=json.loads(f.read_text())['episodes']
def placement(e):return tuple(e[k] for k in ['family','rest_roll_deg','dx','dy','yaw_deg'])
assert not ({placement(e) for e in fresh['episodes']} & {placement(e) for e in prior})
for e in fresh['episodes']:assert not list((W/'datasets').glob('*/'+e['id']))
manifest['episodes']=[e for e in manifest['episodes'] if e['split']!='test']+fresh['episodes'];manifest['proposed_test_gate']=fresh['proposed_test_gate'];(W/'generalization_curriculum_v01.json').write_text(json.dumps(manifest,indent=2))
paths=[p for p in W.iterdir() if p.suffix in ['.py','.json','.usda'] and p.name not in ['STATUS.json','FROZEN_CANDIDATE.json']]
paths += [W/'reports'/n for n in ['inherited_branch_audit.json','neutral_start.json','pinch_geometry02.json','development_coupled_grasp_fit_v03.json','alternative_contact_face_audit.json']]
paths += [W/'learned_models/focused_selector_v01/best.pt',P/'FROZEN_CANDIDATE.json']+new_evidence
hashes={**parent['hashes'],**{str(p.resolve()):hashlib.sha256(p.read_bytes()).hexdigest() for p in paths}}
frozen=dict(created=datetime.datetime.now().astimezone().isoformat(),script=str(W/'actor_multi_grasp_v05.py'),checkpoint=str((W/'policies/grasp_vision_v02_expanded/best.pt').resolve()),execution_override=str(W/'tripod_override_v05.json'),execution_contract=contracts[0],hashes=hashes,test_gate=manifest['proposed_test_gate'],scope='Two newly validated alternate-grasp cases plus six inherited parent validations on byte-identical execution branches; not eight new trials. Four related knife models, two flat faces, bounded board area. No arbitrary-pose or RL-motion qualification.',parent_freeze=str(P/'FROZEN_CANDIDATE.json'),inherited_branch_audit=str(W/'reports/inherited_branch_audit.json'),new_development_rows=rows,fresh_test_manifest=str(W/'fresh_test_manifest_v02.json'),old_test_images_used_for_training_or_fitting=False)
(W/'FROZEN_CANDIDATE.json').write_text(json.dumps(frozen,indent=2));print('Frozen reachable-grasp candidate; 14 new independent placements prepared.')
