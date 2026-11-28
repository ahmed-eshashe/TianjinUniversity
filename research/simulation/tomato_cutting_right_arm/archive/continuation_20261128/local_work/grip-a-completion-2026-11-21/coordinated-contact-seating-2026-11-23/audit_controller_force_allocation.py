from controller_force_allocation import *
from clearance_cache import ClearanceCache
source=json.loads((P/'plateau_v7_sampled_route_audit.json').read_text());assert source['passed'];checker=ClearanceCache();desired=[0,1.37,.78,.6,.55,0];rows=[]
for i,node in enumerate(source['samples']):
 c=node['candidate'];r=solve(c,desired);loaded=None;cap_ok=False
 if r['feasible']:
  desired=r['part_normal_N'];cmd=np.array(c['joint_rad'])+r['preload_rad'];loaded=checker.check(c,cmd);cap_ok=bool(cmd[1]<=.315+1e-9 and np.all(cmd[2:4]<=1.45+1e-9))
 rows.append(dict(source_sample=i,allocation=r,loaded=loaded,controller_caps_ok=cap_ok,passed=bool(r['feasible'] and loaded and loaded['passed'] and cap_ok)));print(i,rows[-1]['passed'],flush=True)
(P/'controller_force_allocation_audit.json').write_text(json.dumps(dict(samples=rows,passed=all(x['passed'] for x in rows),scope='Offline force commands constrained by unchanged controller caps; no clipping used, no native execution'),indent=2))
