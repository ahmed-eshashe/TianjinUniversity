"""Read-only cooked-geometry search for a more distal thumb contact."""
import json,numpy as np
from scipy.optimize import brentq
from cooked_model import Model,R,convex_distance,overlap_radius
m=Model();base=json.loads((R.parent/'side_cage_candidate.json').read_text());q0=np.array(base['joint_rad']);r=np.array(base['hand_rotation_in_knife']);t=np.array(base['hand_root_in_knife_m']);name='right_rh_thumb_distal';rows=[]
def geometry(yaw,pitch):
 q=q0.copy();q[:2]=[yaw,pitch];l=m.hand.transforms(q)[name];br=r@l[:3,:3];bt=t+r@l[:3,3];vs=[v@br.T+bt for v in m.shapes[name]];d=min((convex_distance(v,h) for v in vs for h in m.handle),key=lambda x:x['distance_m']);return q,br,bt,vs,d
for yaw in np.linspace(.55,1.15,31):
 previous=None
 for pitch in np.linspace(.03,.57,23):
  q,br,bt,vs,d=geometry(yaw,pitch);value=d['distance_m']-.0002
  if previous is not None and previous[1]*value<0:
   root=brentq(lambda p:geometry(yaw,p)[4]['distance_m']-.0002,previous[0],pitch,xtol=1e-10);q,br,bt,vs,d=geometry(yaw,root);a=np.array(d['a_m']);b=np.array(d['b_m']);n=(a-b)/d['distance_m'];local=br.T@(a-bt);blade=min(convex_distance(v,h)['distance_m'] for v in vs for h in m.blade)
   if n[1]<-.5 and blade>.002:rows.append(dict(joint_rad=q.tolist(),thumb_witness_local_m=local.tolist(),thumb_point_in_knife_m=b.tolist(),thumb_normal_in_knife=n.tolist(),thumb_gap_m=d['distance_m'],blade_gap_m=blade))
  previous=(pitch,value)
rows.sort(key=lambda x:x['thumb_witness_local_m'][2],reverse=True);(R/'thumb_tip_contact_candidates.json').write_text(json.dumps(rows,indent=2));print('candidates',len(rows));print(json.dumps(rows[:5],indent=2))
