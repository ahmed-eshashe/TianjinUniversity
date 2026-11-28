from friction_board_force_schedule import *
from polish_contacts_precise import polish
from palm_planner import validate
source=json.loads((P/'plateau_v4_force_route_audit.json').read_text());rows=[];seed=json.loads((P.parent/'palm-force-clearance-2026-11-22/repaired_sampled_route.json').read_text())['samples'][105]['audit']['arm_q']
for i,node in enumerate(source['samples']):
 if node['allocation']['feasible']:continue
 c,records=polish(node['candidate']);a=solve(c,[0,2.4,1.4,1.3,.55,0]);r=validate(c,seed) if a['feasible'] else None;row=dict(source_sample=i,allocation=a,geometry=r,passed=bool(a['feasible'] and r and r['passed']));rows.append(row);print(i,row['passed'],a['feasible'],flush=True)
(P/'precise_contact_failure_audit.json').write_text(json.dumps(dict(samples=rows,passed=bool(rows) and all(x['passed'] for x in rows),scope='Offline precision check only; native helper unchanged'),indent=2))
