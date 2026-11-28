from seating_force_targets import *
from clearance_cache import ClearanceCache
n=P/'native_fast_tracked_staged_04';path=json.loads((n/'palm_live_route.json').read_text())['samples'];bias=np.array(json.loads((n/'hybrid_handover.json').read_text())['initial_bias']);rows=[];checker=ClearanceCache()
for i,node in enumerate(path):
 c=node['candidate'];r=solve(c,[0,.6,.6,.6,.55,0]);checks=[]
 if r['feasible']:
  for f in np.linspace(0,1,5):
   b=(1-f)*bias+f*np.array(r['preload_rad']);cmd=np.array(c['joint_rad'])+b;cmd[5]=np.clip(cmd[5],limits[5,0]+1e-5,limits[5,1]-1e-5);q=checker.check(c,cmd);q['thumb_cap_ok']=bool(cmd[1]<=.315);q['passed']=bool(q['passed'] and q['thumb_cap_ok']);checks.append(q)
 row=dict(index=i,allocation=r,loaded_checks=checks,passed=bool(r['feasible'] and len(checks)==5 and all(x['passed'] for x in checks)));rows.append(row);print(i,row['passed'],r.get('part_normal_N'),flush=True)
(P/'seating_pressure_audit.json').write_text(json.dumps(dict(samples=rows,passed=all(x['passed'] for x in rows),scope='Offline supported seating targets and preload interpolation; no native qualification'),indent=2))
