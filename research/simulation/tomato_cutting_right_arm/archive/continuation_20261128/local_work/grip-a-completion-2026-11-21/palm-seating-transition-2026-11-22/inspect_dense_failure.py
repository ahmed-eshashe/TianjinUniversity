import json,numpy as np
from transition_checks import m,R
row=json.loads((R/'dense_route_fast.json').read_text())['samples'][-1];c=row['candidate'];a=m.audit(np.array(c['hand_rotation_in_knife']),np.array(c['hand_root_in_knife_m']),np.array(c['joint_rad']));print([(n,x['handle_overlap_radius_m'],x['handle']['distance_m']) for n,x in a.items() if x['handle_overlap_radius_m']>1e-6]);print(c['joint_rad'])
(R/'dense_failure_geometry.json').write_text(json.dumps(a,indent=2))
