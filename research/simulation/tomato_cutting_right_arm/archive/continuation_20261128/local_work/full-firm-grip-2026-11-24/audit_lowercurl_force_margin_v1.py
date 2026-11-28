from recruitment_screen import *
from lowercurl_margin_force_check_v1 import check
from fast_full_geometry import GeometryCache
nodes=json.loads((P/'lowercurl_full_path_dense_preflight_v1.json').read_text())['samples'];g=GeometryCache();rows=[]
for i,node in enumerate(nodes):
 if i%4 and node['beta']<.64:continue
 if node['beta']>.645:break
 c=node['candidate'];f=check(c)[0];a=g.check(np.array(c['arm_q']),np.array(f['command']),np.array(c['cutting_pose'])) if f['feasible'] else None;ok=bool(f['feasible'] and f['opposition']<-.5 and a and a['board_gap_m']>.003 and a['blade_gap_m']>.002 and not a['self_intersections'] and not a['knife_nonhand_intersections']);rows.append(dict(beta=node['beta'],passed=ok,force=f,loaded=a,candidate=c));print('FORCE_MARGIN',node['beta'],ok,flush=True)
 if not ok:break
(P/'lowercurl_force_margin_v1_audit.json').write_text(json.dumps(dict(passed=bool(rows[-1]['beta']==.645 and all(x['passed'] for x in rows)),samples=rows,scope='Offline force preferences minfinger0.5N/palm0.6N within original limits through first palm pose. Native validation required.'),indent=2))
