from friction_board_force_schedule import *
from fast_extended_contact_target import fast_checked
from palm_planner import interpolated
source=json.loads((P/'plateau_v6_sampled_route_audit.json').read_text());assert source['passed'];old=json.loads((P/'plateau_v3_force_route_audit.json').read_text())['samples'];nodes=source['samples'];changed=[i for i,x in enumerate(nodes) if x['candidate']!=old[i]['candidate']];edges=sorted({j for i in changed for j in [i,i+1] if 0<j<len(nodes)});rows=[]
for end in edges:
 a,b=nodes[end-1],nodes[end];seed=a['geometry']['audit']['arm_q']
 for f in [.25,.5,.75]:
  r=fast_checked(interpolated(a['candidate'],b['candidate'],f),seed);allocation=None
  if r['passed']:allocation=solve(r['candidate'],a['allocation']['part_normal_N']);seed=r['audit']['arm_q']
  row=dict(end_index=end,fraction=f,geometry=r,allocation=allocation,passed=bool(r['passed'] and allocation and allocation['feasible']));rows.append(row);print(end,f,row['passed'],flush=True);(P/'plateau_v6_bridges_partial.json').write_text(json.dumps(dict(samples=rows),indent=2))
(P/'plateau_v6_bridges_audit.json').write_text(json.dumps(dict(samples=rows,passed=all(x['passed'] for x in rows),changed_indices=changed,scope='Additional offline interpolation checks around local repairs only; no native qualification'),indent=2))
