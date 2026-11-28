"""Use thumb yaw/pitch redundancy at fixed wrist and supporting-finger posture."""
import json,numpy as np
from scipy.optimize import least_squares
from transition_checks import m,R,check_pose,force_check,limits,convex_distance,overlap_radius
node=json.loads((R/'force_aware_seating_route.json').read_text())['nodes'][-1];base=node['candidate'];q0=np.array(base['joint_rad']);r=np.array(base['hand_rotation_in_knife']);t=np.array(base['hand_root_in_knife_m']);rows=[]
def signed(vs):
 d,v,h=min([(convex_distance(v,h)['distance_m'],v,h) for v in vs for h in m.handle],key=lambda z:z[0]);return d-2*overlap_radius(v,h) if d<1e-8 else d
for delta in [.105,.11,.115,.12,.125,.13,.135,.14,.145]:
 q=q0.copy();q[0]=np.clip(q0[0]+delta,limits[0,0]+1e-5,limits[0,1]-1e-5)
 def fun(x):
  qq=q.copy();qq[1]=x[0];w=m.world(r,t,qq);res=[1000*(signed(w['right_rh_thumb_distal'])-.00005)];res.extend(1000*min(0,signed(vs)-.00002) for n,vs in w.items() if 'thumb' in n and not n.endswith('distal'));return np.r_[res,.0001*(x[0]-q0[1])]
 sol=least_squares(fun,[q0[1]],bounds=([limits[1,0]+1e-5],[limits[1,1]-1e-5]),diff_step=1e-4,max_nfev=80,ftol=1e-10,xtol=1e-10,gtol=1e-10);q[1]=sol.x[0];c=dict(base,joint_rad=q.tolist());a=m.audit(r,t,q);geo=bool(.00001<a['right_rh_thumb_distal']['handle']['distance_m']<.0001 and max(x['handle_overlap_radius_m'] for x in a.values())<1e-6 and min(x['blade_gap_m'] for x in a.values())>.002);row=dict(delta_yaw_rad=delta,geometry_passed=geo,candidate=c)
 if geo:
  row['force']=force_check(c)
  if row['force']['feasible']:row['full_audit']=check_pose(c,node['audit']['arm_q'])
 rows.append(row);print(delta,'geometry',geo,'force',row.get('force',{}).get('feasible'),'full',row.get('full_audit',{}).get('passed'),flush=True);(R/'thumb_contact_fine_sweep.json').write_text(json.dumps(rows,indent=2))
