from full_ring_loading_force_targets import *
from clearance_cache import ClearanceCache
nodes=json.loads((P/'margin_route_v4_nodes.json').read_text())['samples'];rows=[];checker=ClearanceCache()
for i,node in enumerate(nodes):
 c=node['candidate'];mins=np.array(node['allocation']['minimum_part_normal_N'][1:5]);mins[3]=.75;q=np.array(c['joint_rad']);caps=limits[:,1].copy();caps[1]=.315;caps[2:4]=np.minimum(1.45,q[2:4]+.1);a=solve(c,node['allocation']['part_normal_N'],board_min=.3,command_caps=caps,support_minima=mins);l=checker.check(c,q+a['preload_rad']) if a['feasible'] else None;r=dict(index=i,allocation=a,loaded=l,passed=bool(a['feasible'] and l and l['passed']));rows.append(r)
 if i%50==0 or not r['passed']:print(i,r['passed'],flush=True)
(P/'full_ring_loading_audit.json').write_text(json.dumps(dict(samples=rows,passed=all(r['passed'] for r in rows),scope='Offline stronger ring target across existing full route; existing force safety caps, torque/joint limits and original board floor unchanged. Not enabled in native test.'),indent=2))
