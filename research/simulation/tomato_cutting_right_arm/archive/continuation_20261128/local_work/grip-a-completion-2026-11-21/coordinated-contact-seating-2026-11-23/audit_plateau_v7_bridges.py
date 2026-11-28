from controller_force_allocation import *
from fast_extended_contact_target import fast_checked
from palm_planner import interpolated
from clearance_cache import ClearanceCache
source=json.loads((P/'plateau_v7_sampled_route_audit.json').read_text());assert source['passed'];nodes=source['samples'];prior=json.loads((P/'plateau_v6_bridges_audit.json').read_text())['samples'];old_nodes=json.loads((P/'plateau_v6_sampled_route_audit.json').read_text())['samples'];rows=[];checker=ClearanceCache()
for old in prior:
 if old['end_index'] in [405,406,407]:continue
 end=old['end_index'];assert nodes[end]['candidate']==old_nodes[end]['candidate'] and nodes[end-1]['candidate']==old_nodes[end-1]['candidate'];assert old['passed'];rows.append(dict(old,reused=True))
for end in [405,406,407]:
 a,b=nodes[end-1],nodes[end];seed=a['geometry']['audit']['arm_q']
 for f in [.25,.5,.75]:
  r=fast_checked(interpolated(a['candidate'],b['candidate'],f),seed);rows.append(dict(end_index=end,fraction=f,geometry=r,reused=False))
  if r['passed']:seed=r['audit']['arm_q']
for row in rows:
 r=row['geometry'];a=solve(r['candidate'],nodes[row['end_index']-1]['allocation']['part_normal_N']) if r['passed'] else None;loaded=checker.check(r['candidate'],np.array(r['candidate']['joint_rad'])+a['preload_rad']) if a and a['feasible'] else None;row.update(allocation=a,loaded=loaded,passed=bool(r['passed'] and a and a['feasible'] and loaded and loaded['passed']));print(row['end_index'],row['fraction'],row['passed'],flush=True)
(P/'plateau_v7_bridges_audit.json').write_text(json.dumps(dict(samples=rows,passed=all(x['passed'] for x in rows),scope='Offline local interpolation checks with original geometry/force checks and unchanged controller command caps; no native qualification'),indent=2))
