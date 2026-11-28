from friction_board_force_schedule import *
from palm_planner import validate
from clearance_cache import ClearanceCache
source=json.loads((P/'plateau_v5_force_route_audit.json').read_text());assert source['passed'];prior_force=json.loads((P/'plateau_v3_force_route_audit.json').read_text())['samples'];prior_geometry=json.loads((P/'plateau_v3_geometry_audit.json').read_text())['samples'];bias=np.array(json.loads((P/'native_fast_tracked_staged_04/hybrid_handover.json').read_text())['initial_bias']);checker=ClearanceCache();rows=[];changed=0
for i,node in enumerate(source['samples']):
 c=node['candidate'];same=c==prior_force[i]['candidate'];r=prior_geometry[i]['geometry'] if same else validate(c,prior_geometry[i]['geometry']['audit']['arm_q']);changed+=int(not same);checks=[]
 for b in [bias,np.array(node['allocation']['preload_rad'])]:
  cmd=np.array(c['joint_rad'])+b;cmd[1]=min(.315,cmd[1]);cmd[5]=np.clip(cmd[5],limits[5,0]+1e-5,limits[5,1]-1e-5);checks.append(checker.check(c,cmd))
 row=dict(source_sample=i,geometry=r,reused_identical_candidate_check=same,loaded_checks=checks,passed=bool(r['passed'] and all(x['passed'] for x in checks)));rows.append(row);print(i,row['passed'],same,flush=True)
 (P/'plateau_v5_geometry_partial.json').write_text(json.dumps(dict(samples=rows),indent=2))
(P/'plateau_v5_geometry_audit.json').write_text(json.dumps(dict(samples=rows,passed=all(x['passed'] for x in rows),changed_candidates=changed,scope='Offline sampled route. Identical candidates reuse exact original full checks; all changed candidates fully checked. All loaded commands checked. No native qualification.'),indent=2))
