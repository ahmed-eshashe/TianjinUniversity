from friction_board_force_schedule import *
from polish_contacts_extended import polish
from palm_planner import validate
from clearance_cache import ClearanceCache
source=json.loads((P/'plateau_v6_sampled_route_audit.json').read_text());assert source['passed'];bias=np.array(json.loads((P/'native_fast_tracked_staged_04/hybrid_handover.json').read_text())['initial_bias']);checker=ClearanceCache();desired=[0,2.4,1.4,1.3,.55,0];rows=[]
for i,node in enumerate(source['samples']):
 c=dict(node['candidate']);changed=i in [405,406]
 if changed:
  q=np.array(c['joint_rad']);q[0]+=.004;c['joint_rad']=q.tolist();c,_=polish(c);g=validate(c,node['geometry']['audit']['arm_q'])
 else:g=node['geometry']
 assert c==g['candidate'];a=solve(c,desired);checks=[]
 if a['feasible']:
  desired=a['part_normal_N']
  for b in [bias,np.array(a['preload_rad'])]:
   cmd=np.array(c['joint_rad'])+b;cmd[1]=min(.315,cmd[1]);cmd[5]=np.clip(cmd[5],limits[5,0]+1e-5,limits[5,1]-1e-5);checks.append(checker.check(c,cmd))
 r=dict(source_sample=i,index=node['index'],fraction=node['fraction'],candidate=c,geometry=g,allocation=a,loaded_checks=checks,thumb_yaw_adjustment_rad=.004 if changed else 0.,passed=bool(g['passed'] and a['feasible'] and len(checks)==2 and all(x['passed'] for x in checks)));rows.append(r);print(i,r['passed'],flush=True)
(P/'plateau_v7_sampled_route_audit.json').write_text(json.dumps(dict(samples=rows,passed=all(x['passed'] for x in rows),scope='Offline sampled route with local thumb-yaw transition; exact unchanged geometry checks reused, changed candidates fully checked; allocations/loaded commands rechecked. No native qualification.'),indent=2))
