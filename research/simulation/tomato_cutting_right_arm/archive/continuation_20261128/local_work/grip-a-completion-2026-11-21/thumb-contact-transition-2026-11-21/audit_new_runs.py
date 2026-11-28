from pathlib import Path
import json,hashlib,math
R=Path(__file__).resolve().parent;baseline=Path('/home/omen/Documents/Codex/experiments/vision_knife_pickup_guarded_approach_20261115_v52/actor_guarded_approach_v02.py').read_text();observe=baseline[baseline.index(' def observe():'):baseline.index(' def tick(')];freeze=json.loads((R/'frozen_hashes.json').read_text());changed=[p for p,h in freeze.items() if hashlib.sha256(Path(p).read_bytes()).hexdigest()!=h];assert not changed
rows=[]
for f in sorted(R.glob('*/result.json')):
 x=json.loads(f.read_text());source=(f.parent/'executed_source.py').read_text();assert observe in source
 row=dict(test=f.parent.name,passed=x['passed'],reason=x.get('reason'),sim_s=x['sim_s'],max_contact_load_N=x['max_contact_load_N'],scope=x['scope'],original_observer_retained=True,training=x.get('training'),demonstration_collection=x.get('demonstration_collection'))
 if 'max_acquisition_rotation_rad' in x:row['max_rotation_deg']=math.degrees(x['max_acquisition_rotation_rad'])
 elif 'max_rotation_rad' in x:row['max_rotation_deg']=math.degrees(x['max_rotation_rad'])
 samples=x.get('samples',[]);row['active_planned_motion_s']=.05*sum(bool(s.get('planner')) and not s['planner'].get('contact_recovery',False) for s in samples)
 if samples and samples[-1].get('planner'):row['final_planner']=samples[-1]['planner']
 rows.append(row)
(R/'VALIDATION.json').write_text(json.dumps(dict(baseline_files_checked=len(freeze),baseline_changed=changed,tests=rows,firm_palm_seating_validated=False, full_pickup_to_wrap_validated=False, conclusion='No new motion passed final palm-supported seating. Static cage hold 32b is a hold-only result.'),indent=2));print('Baseline files',len(freeze),'unchanged; completed tests',len(rows))
