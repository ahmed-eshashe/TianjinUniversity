from pathlib import Path
import ast,datetime,hashlib,json
W=Path(__file__).resolve().parent
P=Path('/home/omen/Documents/Codex/experiments/vision_knife_pickup_guarded_approach_20261115_v52')
assert not (W/'EVALUATION_CONTRACT.json').exists()
frozen=json.loads((P/'FROZEN_CANDIDATE.json').read_text())
for name,sha in frozen['hashes'].items():assert hashlib.sha256(Path(name).read_bytes()).hexdigest()==sha,name
assert len(frozen['live_development_rows'])==6 and all(r['success'] for r in frozen['live_development_rows'])
assert frozen['development_is_component_evidence'] and all(r['success'] for r in frozen['final_actor_regression'])
fresh=json.loads((W/'fresh_test_manifest.json').read_text());episodes=fresh['episodes'];assert len(episodes)==12 and fresh['seed']==2026111520
assert {e['family'] for e in episodes}=={'short','wide','medium'}
for family in ['short','wide','medium']:
 for face in [0,180]:assert sum(e['family']==family and e['rest_roll_deg']==face for e in episodes)==2
prior=[]
for directory in P.parent.glob('vision_knife_pickup*'):
 if directory==W:continue
 for name in list(directory.glob('fresh_test_manifest*.json'))+[directory/'generalization_curriculum_v01.json']:
  if not name.exists():continue
  obj=json.loads(name.read_text());prior += obj.get('episodes',[])
keys=['family','rest_roll_deg','dx','dy','yaw_deg']
def place(e):return tuple(e[k] for k in keys)
prior=[e for e in prior if all(k in e for k in keys)]
assert not ({place(e) for e in episodes}&{place(e) for e in prior})
base=json.loads((P/'datasets/open_index_short_development03/configuration.json').read_text())['args']
base['visual_checkpoint']=frozen['checkpoint']
for key,value in frozen['execution_contract'].items():assert base[key]==value
(W/'base_configuration.json').write_text(json.dumps(base,indent=2)+'\n')
order=[f'guarded_test_{family}_face{face}_{repeat:02d}' for repeat in [0,1] for family,face in [('medium',180),('medium',0),('wide',180),('short',180),('wide',0),('short',0)]]
assert set(order)=={e['id'] for e in episodes}
(W/'evaluation_order.json').write_text(json.dumps(dict(order=order,reason='One per trained family/face group before the second placement; declared before observations.'),indent=2)+'\n')
for p in W.glob('*.py'):ast.parse(p.read_text())
screen_references=[Path(p) for p in json.loads((W/'screen_reference_paths.json').read_text())]
paths=[W/'screen_reference_paths.json',*screen_references]+[W/n for n in ['EVALUATION_PLAN.json','prepare_known_evaluation.py','fresh_test_manifest.json','base_configuration.json','evaluation_order.json','run_known_qualification.py','freeze_evaluation.py','workspace_screen_audit.json']]+[P/'FROZEN_CANDIDATE.json']
contract=dict(created=datetime.datetime.now().astimezone().isoformat(),parent_candidate=str(P/'FROZEN_CANDIDATE.json'),parent_script=frozen['script'],evaluation_order=order,hashes={str(p):hashlib.sha256(p.read_bytes()).hexdigest() for p in paths},scope='Three-trained-model actual-grasp reachable-subset qualification. Earlier component passes are not counted as fresh tests. Earlier v44,v47,v49,v51andunseen/four-familygates remain failed.',prior_placements_checked=len({place(e) for e in prior}),candidate_changed_before_freeze=True,physics_changed=False,training=False)
(W/'EVALUATION_CONTRACT.json').write_text(json.dumps(contract,indent=2)+'\n')
print(json.dumps(dict(cases=len(episodes),source_hashes_verified=len(frozen['hashes']),prior_unique_placements=contract['prior_placements_checked'],ready=True)))
