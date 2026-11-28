from contact_control import *
from fast_extended_contact_target import fast_checked
from clearance_cache import ClearanceCache
source=json.loads((P/'margin_route_v4_nodes.json').read_text());assert source['passed'];full=source['samples'];entry=json.loads((P/'native_adaptive_board_entry_13/palm_live_route.json').read_text())['samples'];a=entry[-1]['candidate'];b=full[16]['candidate'];d={key:float(np.max(np.abs(np.array(a[key])-np.array(b[key])))) for key in ['cutting_pose','hand_rotation_in_knife','hand_root_in_knife_m','joint_rad']};seed=entry[-1]['audit']['arm_q'];rows=[];checker=ClearanceCache()
for fraction in [0,.25,.5,.75,1]:
 c=interpolated(a,full[17]['candidate'],fraction);g=fast_checked(c,seed);cmd=np.array(g['candidate']['joint_rad'])+full[17]['allocation']['preload_rad'];l=checker.check(g['candidate'],cmd);rows.append(dict(fraction=fraction,geometry=g,loaded=l,passed=bool(g['passed'] and l['passed'])));seed=g['audit']['arm_q']
(P/'full_route_join_audit.json').write_text(json.dumps(dict(differences=d,samples=rows,passed=all(r['passed'] for r in rows) and max(d.values())<1e-5,scope='Offline nominal live-entry endpoint to full-route node 17. Actual checkpoint state and accumulated corrections still require live revalidation.'),indent=2));print(d,[r['passed'] for r in rows])
