"""Freeze only after six live development combinations pass the numerical change."""
from pathlib import Path
import datetime, hashlib, json

W = Path(__file__).resolve().parent
P = W.parent / 'vision_knife_pickup_shape_grips_20261115_v40'
assert not (W/'FROZEN_CANDIDATE.json').exists()
parent = json.loads((P/'FROZEN_CANDIDATE.json').read_text())
for name, expected in parent['hashes'].items():
    assert hashlib.sha256(Path(name).read_bytes()).hexdigest() == expected, name
old = (P/'actor_multi_grasp_v07.py').read_text()
new = (W/'actor_multi_grasp_v08.py').read_text()
a = new.index(' solver_order_scenes=[]')
b = new.index(" for prim in Usd.PrimRange(sim.stage.GetPrimAtPath('/KitchenEnvironment')):", a)
assert new[:a] + new[b:] == old, 'Only the documented scene solver-order option may differ'
for name in ['controller_legacy_v17.py', 'controller_wide_v18.py', 'sequence_legacy_v02.py',
             'sequence_legacy_v03.py', 'sequence_medium_v01.py', 'focused_grasp_selector_v02.py',
             'pickup_criteria.json', 'contact_budget.py']:
    assert (W/name).read_bytes() == (P/name).read_bytes(), name

pilot = json.loads((W/'datasets/contact_order_pilot01/results.json').read_text())
checks = json.loads((W/'datasets/contact_order_validation01/results.json').read_text())
validation = [(W/'datasets/contact_order_pilot01', r) for r in pilot if r['split'] == 'validation']
validation += [(W/'datasets/contact_order_validation01', r) for r in checks]
assert len(validation) == 6 and all(r['success'] and not r['teacher'] and r['split']=='validation' for _,r in validation)
assert {(r['family'],r['face']) for _,r in validation} == {(f,x) for f in ['short','wide','medium'] for x in [0,180]}
diagnostics = [r for r in pilot if r['split']=='diagnostic']
assert len(diagnostics)==1 and diagnostics[0]['success']
paths = []
contracts = []
for root, row in validation:
    p = root/row['id']
    result = json.loads((p/'result.json').read_text())
    config = json.loads((p/'configuration.json').read_text())
    select = json.loads((p/'grasp_profile_selection.json').read_text())
    prediction = json.loads((p/'visual_prediction.json').read_text())
    selected = json.loads((p/'selected_execution_configuration.json').read_text())
    assert (p/'source.py').read_bytes() == (W/'actor_multi_grasp_v08.py').read_bytes()
    assert json.loads((p/'solver_order_audit.json').read_text())['solve_articulation_contact_last'] is True
    assert json.loads((p/'reset_audit.json').read_text())['one_pose_write_at_episode_reset_only']
    assert result['success'] and result['last']['phase']=='hold' and result['last']['hold_s']>=3.
    assert result['last']['support_N']<.05 and result['last']['minimum_tool_height_m']>.003
    assert result['maximum_contact_load_N']<=50.
    assert prediction['accepted'] and not prediction['ground_truth_pose_input']
    assert not select['external_family_or_rest_pose_input'] and select['confidence']>=.95
    assert select['checkpoint_sha256']==hashlib.sha256((W/'learned_models/supported_selector_v02/best.pt').read_bytes()).hexdigest()
    assert (p/'selected_sequence.py').read_bytes()==(W/selected['sequence']).read_bytes()
    if select['profile'] in ['legacy','wide_support']:
        name={'legacy':'controller_legacy_v17.py','wide_support':'controller_wide_v18.py'}[select['profile']]
        assert (p/'selected_controller.py').read_bytes()==(W/name).read_bytes()
    contracts.append({k:config['args'][k] for k in parent['execution_contract']})
    paths += [x for x in p.iterdir() if x.suffix in ['.py','.json']]
assert all(c==contracts[0] for c in contracts)
for key,value in contracts[0].items():
    if key not in ['grasp','neutral_start']:
        assert value==parent['execution_contract'][key], key

fresh=json.loads((W/'fresh_test_manifest_v05.json').read_text())
assert len(fresh['episodes'])==14 and fresh['seed']==2026111510
prior=[]
for p in [P/'generalization_curriculum_v01.json',P/'prior_curriculum_preserved.json',
          *P.glob('fresh_test_manifest_v*.json')]:
    prior += json.loads(p.read_text())['episodes']
def place(e):
    return tuple(e[k] for k in ['family','rest_roll_deg','dx','dy','yaw_deg'])
assert not ({place(e) for e in fresh['episodes']} & {place(e) for e in prior})
for e in fresh['episodes']:
    assert not list((W/'datasets').glob('*/'+e['id']))
manifest=json.loads((W/'generalization_curriculum_v01.json').read_text())
manifest['episodes']=[e for e in manifest['episodes'] if e['split']!='test']+fresh['episodes']
manifest['partition']='New independent placements, seed2026111510; older failed case kept as diagnostic only, not independent.'
(W/'generalization_curriculum_v01.json').write_text(json.dumps(manifest,indent=2))
order=['order_test_wide_face180_00','order_test_wide_face180_01',
       'order_test_novel_face0_00','order_test_novel_face180_00',
       'order_test_medium_face0_00','order_test_medium_face0_01',
       'order_test_medium_face180_00','order_test_medium_face180_01',
       'order_test_short_face0_00','order_test_short_face0_01',
       'order_test_short_face180_00','order_test_short_face180_01',
       'order_test_wide_face0_00','order_test_wide_face0_01']
assert set(order)=={e['id'] for e in fresh['episodes']}
(W/'evaluation_order.json').write_text(json.dumps(dict(order=order,reason='Prior failure class and unseen shape first; same gate, declared before fresh outcomes.'),indent=2))
paths += [p for p in W.iterdir() if p.suffix in ['.py','.json','.usda'] and p.name not in
          ['FROZEN_CANDIDATE.json','STATUS.json','update_progress.py','finalize_evaluation_report.py']]
paths += [W/'reports'/n for n in ['neutral_start.json','pinch_geometry02.json','contact_order_pilot.json']]
paths += [P/'FROZEN_CANDIDATE.json']
hashes={**parent['hashes'],**{str(p.resolve()):hashlib.sha256(p.read_bytes()).hexdigest() for p in paths}}
frozen=dict(created=datetime.datetime.now().astimezone().isoformat(),script=str(W/'actor_multi_grasp_v08.py'),
            checkpoint=str((W/'policies/grasp_vision_v02_expanded/best.pt').resolve()),
            execution_override=str(W/'contact_order_override_v01.json'),execution_contract=contracts[0],
            hashes=hashes,evaluation_order=order,test_gate=fresh['proposed_test_gate'],
            numerical_change='PhysX solveArticulationContactLast=true; same1920Hz and physical parameters/limits',
            live_development_rows=[r for _,r in validation],diagnostic_rows=diagnostics,
            diagnostic_is_independent=False,test_images_used_for_training_or_grasp_fitting=False,
            scope='Six live development family/face combinations plus one explicitly reused-failure diagnostic. Fresh14-case evaluation required.')
(W/'FROZEN_CANDIDATE.json').write_text(json.dumps(frozen,indent=2))
print('Six-combination candidate frozen; fresh independent evaluation may begin.')
