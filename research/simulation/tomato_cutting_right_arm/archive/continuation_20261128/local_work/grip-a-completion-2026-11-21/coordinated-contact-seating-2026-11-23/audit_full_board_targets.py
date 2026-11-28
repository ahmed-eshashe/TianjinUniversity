from full_path_force_targets import *
from clearance_cache import ClearanceCache
source=json.loads((P/'margin_route_v4_nodes.json').read_text());assert source['passed'];rows=[];checker=ClearanceCache()
for i,node in enumerate(source['samples']):
 minimum=node['allocation']['minimum_part_normal_N'][1:5];a=solve(node['candidate'],node['allocation']['part_normal_N'],board_min=.75,support_minima=minimum);l=checker.check(node['candidate'],np.array(node['candidate']['joint_rad'])+a['preload_rad']) if a['feasible'] else None;r=dict(index=i,allocation=a,loaded=l,passed=bool(a['feasible'] and l and l['passed']));rows.append(r)
 if not r['passed'] or i%25==0:print(i,r['passed'],flush=True)
 if i%25==0:
  t=P/'full_board_targets_partial.tmp';t.write_text(json.dumps(dict(samples=rows),indent=2));t.replace(P/'full_board_targets_partial.json')
(P/'full_board_targets_audit.json').write_text(json.dumps(dict(samples=rows,passed=all(x['passed'] for x in rows),scope='Offline full-route 0.75N modeled board-support feasibility with per-region finger margins and unchanged caps; does not establish measured support'),indent=2))
