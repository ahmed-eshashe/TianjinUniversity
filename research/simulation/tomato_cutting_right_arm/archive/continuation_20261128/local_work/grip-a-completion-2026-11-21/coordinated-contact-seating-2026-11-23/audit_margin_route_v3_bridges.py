from higher_margin_force_allocation_v2 import *
from fast_extended_contact_target import fast_checked
from palm_planner import interpolated
from clearance_cache import ClearanceCache
src=json.loads((P/'margin_route_v3_nodes.json').read_text());assert src['passed'];nodes=src['samples'];base=json.loads((P/'plateau_v9_sampled_route.json').read_text())['samples'];changed=[i for i,x in enumerate(nodes) if x['candidate']!=base[i]['candidate']];edges=sorted({j for i in changed for j in [i,i+1] if 0<j<len(nodes)});rows=[];checker=ClearanceCache()
for end in edges:
 a,b=nodes[end-1],nodes[end];seed=a['geometry']['audit']['arm_q']
 for f in [.25,.5,.75]:
  g=fast_checked(interpolated(a['candidate'],b['candidate'],f),seed);alloc=solve(g['candidate'],a['allocation']['part_normal_N']) if g['passed'] else None;l=checker.check(g['candidate'],np.array(g['candidate']['joint_rad'])+alloc['preload_rad']) if alloc and alloc['feasible'] else None;r=dict(end_index=end,fraction=f,geometry=g,allocation=alloc,loaded=l,passed=bool(g['passed'] and alloc and alloc['feasible'] and l and l['passed']));rows.append(r);print(end,f,r['passed'],flush=True)
  if g['passed']:seed=g['audit']['arm_q']
 if end%5==0:
  temp=P/'margin_route_v3_bridges_partial.tmp';temp.write_text(json.dumps(dict(samples=rows),indent=2));temp.replace(P/'margin_route_v3_bridges_partial.json')
(P/'margin_route_v3_bridges_audit.json').write_text(json.dumps(dict(samples=rows,passed=all(x['passed'] for x in rows),changed_indices=changed,scope='Offline changed-edge checks only; not native qualification'),indent=2))
