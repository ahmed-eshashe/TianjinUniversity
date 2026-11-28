from higher_margin_force_allocation_v2 import *
from clearance_cache import ClearanceCache
source=json.loads((P/'plateau_v9_sampled_route.json').read_text());assert source['passed'];checker=ClearanceCache();rows=[]
for i,node in enumerate(source['samples']):
 a=solve(node['candidate'],node['allocation']['part_normal_N']);l=checker.check(node['candidate'],np.array(node['candidate']['joint_rad'])+a['preload_rad']) if a['feasible'] else None;r=dict(index=i,allocation=a,loaded=l,passed=bool(a['feasible'] and l and l['passed']));rows.append(r)
 if not r['passed'] or i%20==0:print(i,r['passed'],flush=True)
 if i%20==0:(P/'higher_margin_route_partial.json').write_text(json.dumps(dict(samples=rows),indent=2))
(P/'higher_margin_route_audit.json').write_text(json.dumps(dict(samples=rows,passed=all(x['passed'] for x in rows),scope='Offline tighter minimum target forces 0.6N for four fingers, same existing upper caps and physics; no native controller changes'),indent=2))
