from middle_margin_force_allocation import *
from clearance_cache import ClearanceCache
base=json.loads((P/'plateau_v9_sampled_route.json').read_text())['samples'];rows=[];checker=ClearanceCache()
for i in range(374,411):
 node=base[i];a=solve(node['candidate'],node['allocation']['part_normal_N']);l=checker.check(node['candidate'],np.array(node['candidate']['joint_rad'])+a['preload_rad']) if a['feasible'] else None;r=dict(index=i,candidate=node['candidate'],geometry=node['geometry'],allocation=a,loaded=l,passed=bool(a['feasible'] and l and l['passed']));rows.append(r);print(i,r['passed'],flush=True)
(P/'middle_margin_fourth_audit.json').write_text(json.dumps(dict(samples=rows,passed=all(x['passed'] for x in rows),scope='Offline force allocation with middle target >=0.5N, other supporting fingers >=0.6N; original 0.3N support threshold and upper caps unchanged'),indent=2))
