from higher_margin_force_allocation_v2 import *
from fast_extended_contact_target import fast_checked
from palm_planner import interpolated
from clearance_cache import ClearanceCache
v1=json.loads((P/'margin_route_v1_audit.json').read_text())['samples'];v2=json.loads((P/'margin_route_v2_audit.json').read_text())['samples'];results=[]
for switch in [82,83,84]:
 rows=[];checker=ClearanceCache();edges=[(i,v2[i-1],v2[i] if i<switch else v1[i]) for i in range(81,switch+1)]
 for end,a,b in edges:
  assert a['passed'] and b['passed'];seed=a['geometry']['audit']['arm_q']
  for f in [.125,.25,.375,.5,.625,.75,.875]:
   g=fast_checked(interpolated(a['candidate'],b['candidate'],f),seed);alloc=solve(g['candidate'],a['allocation']['part_normal_N']) if g['passed'] else None;l=checker.check(g['candidate'],np.array(g['candidate']['joint_rad'])+alloc['preload_rad']) if alloc and alloc['feasible'] else None;r=dict(end_index=end,fraction=f,geometry=g,allocation=alloc,loaded=l,passed=bool(g['passed'] and alloc and alloc['feasible'] and l and l['passed']));rows.append(r)
   if g['passed']:seed=g['audit']['arm_q']
 result=dict(switch_index=switch,samples=rows,passed=all(x['passed'] for x in rows));results.append(result);print(switch,result['passed'],[(r['end_index'],r['fraction']) for r in rows if not r['passed']],flush=True)
 (P/'margin_switch_locations_partial.json').write_text(json.dumps(dict(samples=results),indent=2))
 if result['passed']:break
(P/'margin_switch_locations_audit.json').write_text(json.dumps(dict(samples=results,passed=any(x['passed'] for x in results),scope='Offline alternative connection locations; native validation still required'),indent=2))
