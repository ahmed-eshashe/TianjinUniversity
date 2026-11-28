from full_ring_loading_force_targets import *
from clearance_cache import ClearanceCache
nodes=json.loads((P/'margin_route_v4_nodes.json').read_text())['samples'];prior=json.loads((P/'full_ring_loading_audit.json').read_text())['samples'];rows=[];checker=ClearanceCache()
for i,node in enumerate(nodes):
 if prior[i]['passed']:rows.append(dict(prior[i],retained=True));continue
 c=node['candidate'];q=np.array(c['joint_rad']);caps=limits[:,1].copy();caps[1]=.315;caps[2:4]=np.minimum(1.45,q[2:4]+.1);trials=[]
 for mins in [[.6,.6,.5,.75],[.5,.5,.5,.75]]:
  a=solve(c,node['allocation']['part_normal_N'],board_min=.3,command_caps=caps,support_minima=mins);l=checker.check(c,q+a['preload_rad']) if a['feasible'] else None;r=dict(minima=mins,allocation=a,loaded=l,passed=bool(a['feasible'] and l and l['passed']));trials.append(r)
  if r['passed']:break
 rows.append(dict(index=i,trials=trials,passed=any(t['passed'] for t in trials)));print(i,rows[-1]['passed'],flush=True)
(P/'balanced_ring_loading_audit.json').write_text(json.dumps(dict(samples=rows,passed=all(r['passed'] for r in rows),scope='Offline alternative finger target minima >=0.5N with stronger ring, original safety threshold0.3N unchanged. Mixed-profile transitions not validated; not enabled in simulation.'),indent=2))
