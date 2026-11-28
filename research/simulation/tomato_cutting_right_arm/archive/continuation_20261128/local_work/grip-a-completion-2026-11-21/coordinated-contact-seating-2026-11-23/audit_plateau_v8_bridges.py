from controller_force_allocation import *
from fast_extended_contact_target import fast_checked
from palm_planner import interpolated
from clearance_cache import ClearanceCache
source=json.loads((P/'plateau_v8_sampled_route_audit.json').read_text());assert source['passed'];nodes=source['samples'];old=json.loads((P/'plateau_v7_sampled_route_audit.json').read_text())['samples'];prior=json.loads((P/'plateau_v7_bridges_audit.json').read_text());assert prior['passed'];changed=[i for i,x in enumerate(nodes) if x['candidate']!=old[i]['candidate']];edges=sorted({j for i in changed for j in [i,i+1] if 0<j<len(nodes)});rows=[];checker=ClearanceCache()
for x in prior['samples']:
 e=x['end_index'];assert nodes[e]['candidate']==old[e]['candidate'] and nodes[e-1]['candidate']==old[e-1]['candidate'];rows.append(dict(x,reused=True))
for end in edges:
 a,b=nodes[end-1],nodes[end];seed=a['geometry']['audit']['arm_q']
 for f in [.25,.5,.75]:
  r=fast_checked(interpolated(a['candidate'],b['candidate'],f),seed);allocation=solve(r['candidate'],a['allocation']['part_normal_N']) if r['passed'] else None;loaded=checker.check(r['candidate'],np.array(r['candidate']['joint_rad'])+allocation['preload_rad']) if allocation and allocation['feasible'] else None;row=dict(end_index=end,fraction=f,geometry=r,allocation=allocation,loaded=loaded,reused=False,passed=bool(r['passed'] and allocation and allocation['feasible'] and loaded and loaded['passed']));rows.append(row);print(end,f,row['passed'],flush=True)
  if r['passed']:seed=r['audit']['arm_q']
  (P/'plateau_v8_bridges_partial.json').write_text(json.dumps(dict(samples=rows),indent=2))
(P/'plateau_v8_bridges_audit.json').write_text(json.dumps(dict(samples=rows,passed=all(x['passed'] for x in rows),changed_indices=changed,scope='Offline additional interpolation checks around repaired regions; original support/geometry checks and actual controller command caps; no native qualification'),indent=2))
