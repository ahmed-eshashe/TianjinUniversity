import json,numpy as np
from transition_checks import m,R,limits,convex_distance,overlap_radius
c=json.loads((R/'palm_normal_seating_polished.json').read_text())['samples'][-1]['candidate'];q=np.array(c['joint_rad']);r=np.array(c['hand_rotation_in_knife']);t=np.array(c['hand_root_in_knife_m']);rows=[]
for delta in [-.15,-.1,-.05,-.02,-.01,0,.01,.02,.05,.1,.15]:
 qq=q.copy();qq[4]=np.clip(q[4]+delta,limits[4,0]+1e-5,limits[4,1]-1e-5);w=m.world(r,t,qq)['right_rh_ring_distal'];gap=min(convex_distance(v,h)['distance_m'] for v in w for h in m.handle);overlap=max(overlap_radius(v,h) for v in w for h in m.handle);rows.append(dict(delta=delta,q=float(qq[4]),gap_m=gap,overlap_m=overlap));print(rows[-1])
(R/'ring_range.json').write_text(json.dumps(dict(original_q=float(q[4]),limits=limits[4].tolist(),samples=rows),indent=2))
