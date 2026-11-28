from clearance_cache import *
import time
p=P;n=p.parent/'ring-supported-handover-2026-11-22/native_handover_03';route=json.loads((n/'palm_live_route.json').read_text())['samples'];state=json.loads((n/'palm_measured_start.json').read_text());ids=json.loads((n/'joint_names.json').read_text())['actor_indices'];bias=np.array(state['target_q'])[ids[7:]]-route[0]['candidate']['joint_rad'];cases=[]
for k in range(len(route)-1):
 for u in np.linspace(0,1,6):
  c=interpolated(route[k]['candidate'],route[k+1]['candidate'],float(u));cases.append((f'path_{k}_{u}',c,np.array(c['joint_rad'])+bias))
rng=np.random.default_rng(23)
for i in range(12):
 c=route[i%len(route)]['candidate'];q=np.array(c['joint_rad'])+bias+rng.uniform(-.03,.03,6);cases.append((f'large_command_{i}',c,q))
c=dict(route[0]['candidate']);K=np.array(c['cutting_pose']);K[2,3]-=.02;c['cutting_pose']=K.tolist();cases.append(('board_collision',c,np.array(c['joint_rad'])+bias))
cache=ClearanceCache();rows=[];full_s=fast_s=0.
for label,c,q in cases:
 t=time.monotonic();full=command_clearance(c,q);full_s+=time.monotonic()-t;t=time.monotonic();fast=cache.check(c,q);fast_s+=time.monotonic()-t
 row=dict(label=label,full=full,cached=fast,passed=(not fast['passed'] or full['passed']) and fast['blade_gap_lower_bound_m']<=full['blade_gap_m']+1e-8 and abs(fast['board_gap_m']-full['board_gap_m'])<1e-9);rows.append(row);print(label,row['passed'],full['passed'],fast['passed'],flush=True)
r=dict(passed=all(x['passed'] for x in rows),samples=rows,full_seconds=full_s,cached_seconds=fast_s,exact_queries=cache.exact_queries,certificates=cache.certificates);(p/'clearance_cache_validation.json').write_text(json.dumps(r,indent=2));print('RESULT',r['passed'],full_s,fast_s,flush=True)
