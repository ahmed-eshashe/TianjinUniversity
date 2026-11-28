from friction_board_force_schedule import *
from fast_extended_contact_target import fast_checked
from clearance_cache import ClearanceCache
source=json.loads((P/'plateau_v3_geometry_audit.json').read_text());force=json.loads((P/'plateau_v3_force_route_audit.json').read_text())['samples'];bias=np.array(json.loads((P/'native_fast_tracked_staged_04/hybrid_handover.json').read_text())['initial_bias']);checker=ClearanceCache();rows=[]
for node in source['samples']:
 if node['passed']:continue
 i=node['source_sample'];c=force[i]['candidate'];r=fast_checked(c,node['geometry']['audit']['arm_q']);allocation=None;loaded=[]
 if r['passed']:
  allocation=solve(r['candidate'],force[i]['allocation']['part_normal_N'])
  if allocation['feasible']:
   for b in [bias,np.array(allocation['preload_rad'])]:
    cmd=np.array(r['candidate']['joint_rad'])+b;cmd[1]=min(.315,cmd[1]);cmd[5]=np.clip(cmd[5],limits[5,0]+1e-5,limits[5,1]-1e-5);loaded.append(checker.check(r['candidate'],cmd))
 row=dict(source_sample=i,geometry=r,allocation=allocation,loaded=loaded,passed=bool(r['passed'] and allocation and allocation['feasible'] and len(loaded)==2 and all(x['passed'] for x in loaded)));rows.append(row);print(i,row['passed'],r.get('refit_method'),flush=True);(P/'plateau_refinement_partial.json').write_text(json.dumps(dict(samples=rows),indent=2))
(P/'plateau_refinement_audit.json').write_text(json.dumps(dict(samples=rows,passed=len(rows)==6 and all(x['passed'] for x in rows),scope='Offline repair of six combined-validation failures; new candidates, original failures preserved'),indent=2))
