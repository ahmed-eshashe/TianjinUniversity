from pathlib import Path
import json,hashlib
P=Path(__file__).resolve().parent;base=json.loads((P/'plateau_v9_sampled_route.json').read_text())['samples'];force=json.loads((P/'higher_margin_route_audit.json').read_text())['samples'];a=json.loads((P/'margin_route_v1_audit.json').read_text())['samples'];b=json.loads((P/'margin_route_v2_audit.json').read_text())['samples'];special=next(x for x in json.loads((P/'higher_margin_382_search.json').read_text())['samples'][0]['trials'] if x['passed'] and x['axis']=='x' and x['angle_deg']==.1);rows=[]
for i,node in enumerate(base):
 if force[i]['passed']:r=dict(index=i,candidate=node['candidate'],geometry=node['geometry'],allocation=force[i]['allocation'],loaded=force[i]['loaded'],source='v9',passed=True)
 elif a[i]['passed']:r=dict(a[i],source='margin_v1')
 elif b[i]['passed']:r=dict(b[i],source='margin_v2')
 else:assert i==382;r=dict(index=i,candidate=special['candidate'],geometry=special['geometry'],allocation=special['allocation'],loaded=special['loaded'],source='382_x_0.1',passed=True)
 rows.append(r)
report=dict(samples=rows,passed=all(x['passed'] for x in rows),native_qualified=False,bridges_qualified=False,scope='Offline union of individually validated higher-margin poses; connections require separate checks')
(P/'margin_route_v3_nodes.json').write_text(json.dumps(report,indent=2));print('All',len(rows),'nodes pass; bridges unqualified.')
