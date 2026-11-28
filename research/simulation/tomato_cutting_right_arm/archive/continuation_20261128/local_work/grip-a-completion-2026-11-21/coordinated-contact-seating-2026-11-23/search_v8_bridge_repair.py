from controller_force_allocation import *
from fast_extended_contact_target import fast_checked
from scipy.spatial.transform import Rotation
from clearance_cache import ClearanceCache
source=json.loads((P/'plateau_v8_bridges_audit.json').read_text());bad=[x for x in source['samples'] if not x['passed']];assert len(bad)==1
node=bad[0];rows=[];checker=ClearanceCache()
for angle in [0.,-.025,.025,-.05,.05,-.1,.1]:
 c=dict(node['geometry']['candidate']);c['hand_rotation_in_knife']=(Rotation.from_euler('y',angle,degrees=True).as_matrix()@np.array(c['hand_rotation_in_knife'])).tolist()
 g=fast_checked(c,node['geometry']['audit']['arm_q']);a=solve(g['candidate'],node['allocation']['desired_part_normal_N']) if g['passed'] else None;l=checker.check(g['candidate'],np.array(g['candidate']['joint_rad'])+a['preload_rad']) if a and a['feasible'] else None
 r=dict(angle_deg=angle,geometry=g,allocation=a,loaded=l,passed=bool(g['passed'] and a and a['feasible'] and l and l['passed']));rows.append(r);print(angle,r['passed'],flush=True)
(P/'v8_bridge_repair_search.json').write_text(json.dumps(dict(samples=rows,scope='Offline wrist alternatives for failed intermediate pose; no physics or safety changes'),indent=2))
