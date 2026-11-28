from higher_margin_force_allocation_v2 import *
from fast_extended_contact_target import fast_checked
from scipy.spatial.transform import Rotation
from clearance_cache import ClearanceCache
source=json.loads((P/'margin_route_v3_bridges_audit.json').read_text())['samples'];nodes=[x for x in source if not x['passed'] and x['fraction']==.5];assert len(nodes)==2;rows=[];checker=ClearanceCache()
for node in nodes:
 trials=[]
 for axis,angle in [(a,d) for d in [.05,-.05,.1,-.1,.25,-.25,.5,-.5] for a in ['x','y','z']]:
  c=dict(node['geometry']['candidate']);c['hand_rotation_in_knife']=(Rotation.from_euler(axis,angle,degrees=True).as_matrix()@np.array(c['hand_rotation_in_knife'])).tolist();g=fast_checked(c,node['geometry']['audit']['arm_q']);alloc=solve(g['candidate'],node['allocation']['desired_part_normal_N']) if g['passed'] else None;l=checker.check(g['candidate'],np.array(g['candidate']['joint_rad'])+alloc['preload_rad']) if alloc and alloc['feasible'] else None;trials.append(dict(axis=axis,angle_deg=angle,geometry=g,allocation=alloc,loaded=l,passed=bool(g['passed'] and alloc and alloc['feasible'] and l and l['passed'])))
 row=dict(end_index=node['end_index'],trials=trials,passing=[(x['axis'],x['angle_deg']) for x in trials if x['passed']]);rows.append(row);print(row['end_index'],row['passing'],flush=True);(P/'margin_bridge_repair_search.json').write_text(json.dumps(dict(samples=rows,scope='Offline higher-margin intermediate-pose repairs; connection and native checks still required'),indent=2))
