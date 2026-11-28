import json,numpy as np
from scipy.optimize import least_squares
from cooked_model import Model,R,convex_distance,overlap_radius
m=Model();c=json.loads((R/'placement_route_audit.json').read_text())['candidate'];rr=np.array(c['hand_rotation_in_knife']);t=np.array(c['hand_root_in_knife_m']);q0=np.array(c['closed_q']);rows=[]
for delta in [-.03,-.02,-.01,0,.01,.02,.03]:
 q=q0.copy();q[0]+=delta
 def fun(z):
  q[1]=z[0];vs=m.world(rr,t,q)['right_rh_thumb_distal'];d,v,h=min((convex_distance(v,h)['distance_m'],v,h) for v in vs for h in m.handle);return [(d-2*overlap_radius(v,h) if d<1e-8 else d)-.00005]
 s=least_squares(fun,[q0[1]],bounds=([.015],[.315]),diff_step=1e-4,gtol=1e-13,ftol=1e-13,xtol=1e-13);q[1]=s.x[0];a=m.audit(rr,t,q);row=dict(yaw_delta_rad=delta,closed_q=q.tolist(),thumb_gap_m=a['right_rh_thumb_distal']['handle']['distance_m'],blade_gap_m=min(x['blade_gap_m'] for x in a.values()),max_handle_overlap_m=max(x['handle_overlap_radius_m'] for x in a.values()),thumb_position_headroom_rad=.315-q[1]);rows.append(row);print(row,flush=True)
(R/'thumb_preshape_screen.json').write_text(json.dumps(rows,indent=2))
