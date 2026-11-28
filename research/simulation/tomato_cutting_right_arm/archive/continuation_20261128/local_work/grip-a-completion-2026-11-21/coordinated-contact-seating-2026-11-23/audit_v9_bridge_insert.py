from controller_force_allocation import *
from fast_extended_contact_target import fast_checked
from palm_planner import interpolated
from clearance_cache import ClearanceCache
src=json.loads((P/'plateau_v8_sampled_route_audit.json').read_text())['samples'];repair=next(x for x in json.loads((P/'v8_bridge_repair_search.json').read_text())['samples'] if x['passed']);mid=repair['geometry'];ends=[src[20]['geometry'],mid,src[21]['geometry']];rows=[];checker=ClearanceCache();desired=src[20]['allocation']['part_normal_N']
for e in [1,2]:
 a,b=ends[e-1],ends[e];seed=a['audit']['arm_q']
 for f in [.125,.25,.375,.5,.625,.75,.875,1.]:
  g=fast_checked(interpolated(a['candidate'],b['candidate'],f),seed);alloc=solve(g['candidate'],desired) if g['passed'] else None;l=checker.check(g['candidate'],np.array(g['candidate']['joint_rad'])+alloc['preload_rad']) if alloc and alloc['feasible'] else None
  r=dict(segment=e,fraction=f,geometry=g,allocation=alloc,loaded=l,passed=bool(g['passed'] and alloc and alloc['feasible'] and l and l['passed']));rows.append(r);print(e,f,r['passed'],flush=True)
  if r['passed']:seed=g['audit']['arm_q'];desired=alloc['part_normal_N']
  (P/'v9_bridge_insert_partial.json').write_text(json.dumps(dict(samples=rows),indent=2))
(P/'v9_bridge_insert_audit.json').write_text(json.dumps(dict(samples=rows,passed=all(x['passed'] for x in rows),inserted_candidate=mid['candidate'],scope='Offline local bridge; remaining route retains v8 sampled and bridge provenance; not native qualification'),indent=2))
