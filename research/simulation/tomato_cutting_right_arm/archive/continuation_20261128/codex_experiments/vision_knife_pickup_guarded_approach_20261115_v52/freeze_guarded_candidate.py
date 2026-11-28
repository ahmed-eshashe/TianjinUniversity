from pathlib import Path
import ast,json,hashlib,datetime,difflib
W=Path(__file__).resolve().parent;P=W.parent/'vision_knife_pickup_open_thumb_20261115_v50';Q=W.parent/'vision_knife_pickup_open_thumb_qualification_20261115_v51'
assert not(W/'FROZEN_CANDIDATE.json').exists()
parent=json.loads((P/'FROZEN_CANDIDATE.json').read_text())
for name,sha in parent['hashes'].items():assert hashlib.sha256(Path(name).read_bytes()).hexdigest()==sha,name
reports={tag:json.loads((W/'reports'/f'{tag}.json').read_text()) for tag in ['open_index_short_failure_replay02','open_index_short_development03']}
assert all(r['success'] and not r['independent'] for r in reports.values())
for tag in reports:
 out=W/'datasets'/tag;r=json.loads((out/'result.json').read_text());assert r['success'] and r['maximum_contact_load_N']<=50 and r['last']['hold_s']>=3 and r['last']['support_N']<.05
 assert (out/'source.py').read_bytes()==(W/'actor_guarded_approach_v02.py').read_bytes()
 assert json.loads((out/'reset_audit.json').read_text())['one_pose_write_at_episode_reset_only']
 assert json.loads((out/'motion_preflight.json').read_text())['accepted'] and json.loads((out/'guarded_remainder_preflight.json').read_text())['accepted']
for name in ['controller_wide_v18.py','sequence_medium_v01.py','sequence_legacy_v03.py','sequence_tripod_preflight_v01.py','sequence_wide_preflight_v01.py','motion_preflight.py','grasp_candidate_v09.json','grasp_candidate_v10.json','visual_tripod_v03.py','visual_grasp_v02.py']:
 assert (W/name).read_bytes()==(P/name).read_bytes(),name
diff=''.join(difflib.unified_diff((P/'actor_open_thumb_v02.py').read_text().splitlines(True),(W/'actor_guarded_approach_v02.py').read_text().splitlines(True),fromfile='frozen_v50',tofile='candidate_v52'))
(W/'reports/controller_diff.txt').write_text(diff)
execution={**parent['execution_contract'],'grasp':str(W/'grasp_candidate_v09.json'),'neutral_start':str(W/'reports/neutral_start.json')}
a=json.loads((W/'datasets/open_index_short_development03/configuration.json').read_text())['args'];assert all(a[k]==v for k,v in execution.items())
paths=[p for p in W.iterdir() if p.is_file() and p.suffix in ['.py','.json','.usda'] and p.name not in ['STATUS.json','FROZEN_CANDIDATE.json','monitor_recovery.py','update_active_progress.py']]+list((W/'reports').glob('*.json'))+[W/'PLAN.txt',W/'reports/controller_diff.txt',Q/'EVALUATION_CONTRACT.json',Q/'reports/final_qualification.json',Q/'datasets/open_thumb_independent01/results.json']
for tag in reports:paths += [W/'datasets'/tag/n for n in ['result.json','configuration.json','guarded_remainder_preflight.json','reset_audit.json','source.py']]
for p in W.glob('*.py'):ast.parse(p.read_text())
frozen=dict(created=datetime.datetime.now().astimezone().isoformat(),script=str(W/'actor_guarded_approach_v02.py'),checkpoint=parent['checkpoint'],execution_contract=execution,hashes={**parent['hashes'],**{str(p):hashlib.sha256(p.read_bytes()).hexdigest() for p in paths}},live_development_rows=parent['live_development_rows'],development_is_component_evidence=True,development_sources=parent['development_sources'],final_actor_regression=[reports['open_index_short_development03']],reused_short_diagnostic=reports['open_index_short_failure_replay02'],scope='Inherited six component groups,one final-actor opposite-face short development regression,and one reused short failure diagnostic. Not six new final-actor episodes. v52changes short/default-tripod pre-index to0.72rad before existing boardheight correction;short descent4s and first-contact stop;original final lift target,rechecked remaining path. Medium/wide behavior unchanged fromv50. Fresh independent qualification required.',physical_parameters_unchanged=True,test_images_used_for_training_or_grasp_fitting=False,previous_test_traces_used_for_recovery=True,recovery_evidence_note='Prior failed tests were promoted to development diagnostics;never counted in new qualification.',no_attachment=True,parent_candidate=str(P/'FROZEN_CANDIDATE.json'),previous_gate='v51FAILED4/6attempted,6unattempted;notrescored',recovery_v01='FAILEDthumbcontactstop;preserved')
(W/'FROZEN_CANDIDATE.json').write_text(json.dumps(frozen,indent=2)+'\n');print(json.dumps(dict(ready=True,hashes=len(frozen['hashes']))))
