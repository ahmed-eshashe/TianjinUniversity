from higher_margin_force_allocation import *
from clearance_cache import ClearanceCache
source=json.loads((P/'plateau_v9_sampled_route.json').read_text());checker=ClearanceCache();rows=[]
for i in [0,20,21,100,156,300,380,381,382,400,450,500,550,600,663]:
 node=source['samples'][i];a=solve(node['candidate'],node['allocation']['part_normal_N']);l=checker.check(node['candidate'],np.array(node['candidate']['joint_rad'])+a['preload_rad']) if a['feasible'] else None;r=dict(index=i,allocation=a,loaded=l,passed=bool(a['feasible'] and l and l['passed']));rows.append(r);print(i,r['passed'],flush=True)
(P/'higher_margin_sparse_audit.json').write_text(json.dumps(dict(samples=rows,passed=all(x['passed'] for x in rows),scope='Offline higher target-force margin feasibility; no native controller change'),indent=2))
