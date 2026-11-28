from higher_margin_force_allocation_v2 import *
from fast_extended_contact_target import fast_checked
from palm_planner import interpolated
from clearance_cache import ClearanceCache
nodes=json.loads((P/'margin_route_v3_nodes.json').read_text())['samples'];source=json.loads((P/'margin_bridge_repair_search.json').read_text())['samples'];results=[]
for group in source:
 end=group['end_index'];trials=[];selected=None
 for candidate in [x for x in group['trials'] if x['passed']]:
  ends=[nodes[end-1]['geometry'],candidate['geometry'],nodes[end]['geometry']];rows=[];checker=ClearanceCache();desired=nodes[end-1]['allocation']['part_normal_N']
  for segment in [1,2]:
   a,b=ends[segment-1],ends[segment];seed=a['audit']['arm_q']
   for f in [.125,.25,.375,.5,.625,.75,.875,1.]:
    g=fast_checked(interpolated(a['candidate'],b['candidate'],f),seed);alloc=solve(g['candidate'],desired) if g['passed'] else None;l=checker.check(g['candidate'],np.array(g['candidate']['joint_rad'])+alloc['preload_rad']) if alloc and alloc['feasible'] else None;r=dict(segment=segment,fraction=f,geometry=g,allocation=alloc,loaded=l,passed=bool(g['passed'] and alloc and alloc['feasible'] and l and l['passed']));rows.append(r)
    if r['passed']:seed=g['audit']['arm_q'];desired=alloc['part_normal_N']
  trial=dict(axis=candidate['axis'],angle_deg=candidate['angle_deg'],inserted_geometry=candidate['geometry'],samples=rows,passed=all(x['passed'] for x in rows));trials.append(trial);print(end,trial['axis'],trial['angle_deg'],trial['passed'],[(x['segment'],x['fraction']) for x in rows if not x['passed']],flush=True)
  temp=P/'margin_bridge_detours_partial.tmp';temp.write_text(json.dumps(dict(completed=results,current=dict(end_index=end,trials=trials)),indent=2));temp.replace(P/'margin_bridge_detours_partial.json')
  if trial['passed']:selected=trial;break
 results.append(dict(end_index=end,trials=trials,selected=selected,passed=selected is not None))
(P/'margin_bridge_detours_audit.json').write_text(json.dumps(dict(samples=results,passed=all(x['passed'] for x in results),scope='Offline denser detour connections with higher force margins; no native qualification'),indent=2))
