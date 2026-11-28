import json,hashlib
from pathlib import Path
R=Path(__file__).resolve().parent
rows=[]
for f in sorted(R.glob('*/result.json')):
 x=json.loads(f.read_text());rows.append(dict(test=f.parent.name,passed=x.get('passed'),reason=x.get('reason'),sim_s=x.get('sim_s'),max_slip_m=x.get('max_slip_m'),max_rotation_rad=x.get('max_rotation_rad'),max_contact_load_N=x.get('max_contact_load_N'),scope=x.get('scope'),retention_metrics={k:v for k,v in x.items() if k.startswith('max_') and k!='max_contact_load_N'},result_path=str(f)))
freeze=json.loads((R/'frozen_hashes.json').read_text());changed=[p for p,h in freeze.items() if hashlib.sha256(Path(p).read_bytes()).hexdigest()!=h]
out=dict(scope='Isolated candidate-A grip engineering; no training or demonstration collection.',baseline_files_checked=len(freeze),baseline_changed=changed,native_tests=rows,full_pickup_to_wrap_validated=False,tomato_cutting_validated=False)
(R/'CURRENT_VALIDATION.json').write_text(json.dumps(out,indent=2));print('Baseline',len(freeze),'changed',len(changed),'tests',len(rows))
