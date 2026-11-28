from friction_board_force_schedule import *
from clearance_cache import ClearanceCache
v3=json.loads((P/'plateau_v3_force_route_audit.json').read_text())['samples'];g3=json.loads((P/'plateau_v3_geometry_audit.json').read_text())['samples'];v5=json.loads((P/'plateau_v5_force_route_audit.json').read_text())['samples'];g5=json.loads((P/'plateau_v5_geometry_audit.json').read_text())['samples'];bias=np.array(json.loads((P/'native_fast_tracked_staged_04/hybrid_handover.json').read_text())['initial_bias']);checker=ClearanceCache();desired=[0,2.4,1.4,1.3,.55,0];rows=[]
for i,node in enumerate(v5):
 revert=i in [405,407];c=(v3 if revert else v5)[i]['candidate'];g=(g3 if revert else g5)[i]['geometry'];assert c==(v3 if revert else v5)[i]['candidate'];allocation=solve(c,desired);loaded=[]
 if allocation['feasible']:
  desired=allocation['part_normal_N']
  for b in [bias,np.array(allocation['preload_rad'])]:
   cmd=np.array(c['joint_rad'])+b;cmd[1]=min(.315,cmd[1]);cmd[5]=np.clip(cmd[5],limits[5,0]+1e-5,limits[5,1]-1e-5);loaded.append(checker.check(c,cmd))
 row=dict(source_sample=i,index=node['index'],fraction=node['fraction'],candidate=c,geometry=g,geometry_source='plateau_v3_geometry_audit.json' if revert else 'plateau_v5_geometry_audit.json',allocation=allocation,loaded_checks=loaded,passed=bool(g['passed'] and allocation['feasible'] and len(loaded)==2 and all(x['passed'] for x in loaded)));rows.append(row);print(i,row['passed'],flush=True)
(P/'plateau_v6_sampled_route_audit.json').write_text(json.dumps(dict(samples=rows,passed=all(x['passed'] for x in rows),scope='Offline sampled route only. Exact candidate geometry checks reused with provenance; allocations and loaded commands rechecked. Intermediate continuous motion and native execution remain unqualified.'),indent=2))
