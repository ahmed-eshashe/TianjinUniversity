import json,numpy as np
from scipy.optimize import brentq
from scipy.spatial.transform import Rotation
from cooked_model import Model,R,convex_distance,overlap_radius
P=R.parent.parent/'demonstration-pilot-run-2026-11-18/recording_pilot_medium_face0_00_on';saved=json.loads((P/'result.json').read_text())['last'];jn=json.loads((P/'joint_names.json').read_text());q=np.array([saved['q'][i] for i in jn['actor_indices']]);m=Model()
def matrix(p):
 a=np.eye(4);a[:3,:3]=Rotation.from_quat(p[3:]).as_matrix();a[:3,3]=p[:3];return a
K=matrix(saved['knife_pose']);H=matrix(saved['hand_pose']);T=np.linalg.inv(K)@H;rr=T[:3,:3];tt=T[:3,3];rows=[]
for finger,j in [('ring',4),('pinky',5)]:
 name='right_rh_'+finger+'_distal'
 def gap(v):
  qq=q[7:].copy();qq[j]=v;vs=m.world(rr,tt,qq)[name];return min(convex_distance(a,b)['distance_m'] for a in vs for b in m.handle)
 grid=np.linspace(q[7+j],.6,100);hit=next((i for i,x in enumerate(grid) if gap(x)<.00005),None)
 if hit is None:rows.append(dict(finger=finger,contact_found=False));continue
 v=brentq(lambda a:gap(a)-.00005,grid[hit],grid[hit-1],xtol=1e-10);checks=[]
 for x in np.linspace(q[7+j],v,25):
  qq=q[7:].copy();qq[j]=x;world=m.world(rr,tt,qq);moving={n:vs for n,vs in world.items() if finger in n};blade=min(convex_distance(a,b)['distance_m'] for vs in moving.values() for a in vs for b in m.blade);inter=[]
  for n,vs in moving.items():
   for other,ovs in world.items():
    if finger in other or other=='right_rh_hand_base_link':continue
    ov=max(overlap_radius(a,b) for a in vs for b in ovs)
    if ov>1e-6:inter.append(dict(a=n,b=other,overlap_m=ov))
  checks.append(dict(joint_rad=float(x),blade_gap_m=blade,cross_digit_intersections=inter))
 rows.append(dict(finger=finger,joint_index=j,contact_found=True,start_q=float(q[7+j]),contact_q=float(v),min_blade_gap_m=min(x['blade_gap_m'] for x in checks),path_cross_digit_clear=all(not x['cross_digit_intersections'] for x in checks),checks=checks));print(finger,v,rows[-1]['min_blade_gap_m'],rows[-1]['path_cross_digit_clear'],flush=True)
(R/'recruitment_screen.json').write_text(json.dumps(dict(scope='Offline opening sweep at recorded pickup pose; actual live state must be checked again before motion.',saved_initial_q=q.tolist(),knife_pose=saved['knife_pose'],hand_pose=saved['hand_pose'],candidates=rows),indent=2))
