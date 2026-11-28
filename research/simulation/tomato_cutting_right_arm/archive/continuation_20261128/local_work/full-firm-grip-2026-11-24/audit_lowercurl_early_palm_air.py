from recruitment_screen import *
from lowercurl_full_path_force_check import check
from fast_full_geometry import GeometryCache
nodes=json.loads((P/'lowercurl_full_path_dense_preflight_v1.json').read_text())['samples'];g=GeometryCache();rows=[]
for node in nodes:
 if node['force']['loads_N'][0]<.3:continue
 c=node['candidate'];f=check(c)[1];a=g.check(np.array(c['arm_q']),np.array(f['command']),np.array(c['cutting_pose'])) if f['feasible'] else None;ok=bool(f['feasible'] and f['opposition']<-.5 and a and a['board_gap_m']>.003 and a['blade_gap_m']>.002 and not a['self_intersections'] and not a['knife_nonhand_intersections']);rows.append(dict(beta=node['beta'],degrees=node['degrees'],passed=ok,force=f,loaded=a,candidate=c));print('EARLY_PALM_AIR',node['beta'],ok,flush=True)
 if ok:break
(P/'lowercurl_early_palm_air_audit.json').write_text(json.dumps(dict(passed=any(r['passed'] for r in rows),samples=rows,scope='Earliest sampled static palm pose with air force feasibility; no lift path/native proof'),indent=2))
