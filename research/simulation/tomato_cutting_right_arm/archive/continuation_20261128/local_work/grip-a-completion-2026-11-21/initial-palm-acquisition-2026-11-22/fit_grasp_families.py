"""Alternative hand-around-handle arrangements; offline geometry only."""
import json,numpy as np
from scipy.optimize import least_squares
from scipy.spatial.transform import Rotation
from cooked_model import Model,R,convex_distance,overlap_radius
m=Model();old=R.parent/'supported-palm-approach-2026-11-22';base=json.loads((old/'grounded_palm_target_screen.json').read_text())['candidate'];rr=np.array(base['hand_rotation_in_knife']);tt=np.array(base['hand_root_in_knife_m']);q0=np.array(base['joint_rad']);pivot=np.concatenate(m.handle).mean(0);names=['right_rh_hand_base_link']+['right_rh_'+f+'_distal' for f in ['thumb','index','middle','ring']];joints=['right_rh_thumb_cmc_yaw','right_rh_thumb_cmc_pitch']+['right_rh_'+f+'_mcp_pitch' for f in ['index','middle','ring','pinky']];limits=np.array([m.hand.kin.limits[n] for n in joints]);results=[]
def signed(vs):
 d,v,h=min([(convex_distance(v,h)['distance_m'],v,h) for v in vs for h in m.handle],key=lambda a:a[0]);return d-2*overlap_radius(v,h) if d<1e-8 else d
for angle in [180,90,270,45,135,225,315]:
 rot=Rotation.from_euler('x',angle,degrees=True).as_matrix();r=rot@rr;t0=pivot+rot@(tt-pivot)
 def residual(x):
  q=x[3:];w=m.world(r,t0+x[:3]/1000,q)
  res=[1000*(signed(w[n])-.00005) for n in names]
  res.extend(1000*min(0.,signed(vs)-.00002) for n,vs in w.items() if n not in names)
  return np.r_[res,.0001*x[:3],.0001*(q-q0)]
 sol=least_squares(residual,np.r_[np.zeros(3),q0],bounds=(np.r_[[-25]*3,limits[:,0]+1e-5],np.r_[[25]*3,limits[:,1]-1e-5]),diff_step=1e-4,max_nfev=100,ftol=1e-8,xtol=1e-8,gtol=1e-8)
 t=t0+sol.x[:3]/1000;q=sol.x[3:];a=m.audit(r,t,q);w=m.world(r,t,q);bad=[]
 for i,n in enumerate(names[1:]):
  for other in names[i+2:]:
   ov=max(overlap_radius(v,h) for v in w[n] for h in w[other])
   if ov>1e-6:bad.append([n,other,ov])
 normals=[(np.array(a[n]['handle']['a_m'])-a[n]['handle']['b_m'])/max(a[n]['handle']['distance_m'],1e-12) for n in names[1:]]
 valid=bool(all(.00001<a[n]['handle']['distance_m']<.0001 for n in names) and max(x['handle_overlap_radius_m'] for x in a.values())<1e-6 and min(x['blade_gap_m'] for x in a.values())>.002 and normals[0]@normals[1]<-.5 and not bad)
 row=dict(hand_roll_about_handle_deg=angle,geometry_passed=valid,thumb_index_opposition=float(normals[0]@normals[1]),cross_digit_intersections=bad,candidate=dict(hand_rotation_in_knife=r.tolist(),hand_root_in_knife_m=t.tolist(),joint_rad=q.tolist(),geometry=a));results.append(row);print(angle,valid,'gaps',[a[n]['handle']['distance_m']*1000 for n in names],'blade',min(x['blade_gap_m'] for x in a.values())*1000,flush=True);(R/'alternative_grasp_families.json').write_text(json.dumps(results,indent=2))
