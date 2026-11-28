from friction_board_force_schedule import *
from palm_planner import validate
from clearance_cache import ClearanceCache
source=json.loads((P/'plateau_v3_force_route_audit.json').read_text());assert source['passed'];old=json.loads((P.parent/'palm-force-clearance-2026-11-22/repaired_sampled_route.json').read_text())['samples'];seed=old[0]['audit']['arm_q'];initial_bias=np.array(json.loads((P/'native_fast_tracked_staged_04/hybrid_handover.json').read_text())['initial_bias']);checker=ClearanceCache();rows=[]
for i,node in enumerate(source['samples']):
 c=node['candidate'];r=validate(c,seed);q=np.array(c['joint_rad']);initial=q+initial_bias;initial[1]=min(.315,initial[1]);initial[5]=np.clip(initial[5],limits[5,0]+1e-5,limits[5,1]-1e-5);allocated=q+np.array(node['allocation']['preload_rad']);initial_check=checker.check(c,initial);allocated_check=checker.check(c,allocated);row=dict(source_sample=i,original_index=node['index'],fraction=node['fraction'],geometry=r,initial_loaded_command=initial_check,allocated_loaded_command=allocated_check,passed=bool(r['passed'] and initial_check['passed'] and allocated_check['passed']));rows.append(row)
 if r['passed']:seed=r['audit']['arm_q']
 print(i,row['passed'],r['passed'],initial_check['passed'],allocated_check['passed'],flush=True)
 (P/'plateau_v3_geometry_partial.json').write_text(json.dumps(dict(samples=rows,scope='Offline only; no native qualification'),indent=2))
(P/'plateau_v3_geometry_audit.json').write_text(json.dumps(dict(samples=rows,passed=all(x['passed'] for x in rows),scope='Offline full geometry and loaded-command checks; no native qualification'),indent=2))
