import json,time
import numpy as np
from scipy.spatial import ConvexHull
from scipy.spatial.transform import Rotation
from scipy.optimize import least_squares
from cooked_model import Model,R,convex_distance,overlap_radius
m=Model();prior=json.loads((R.parent/'grip-feasibility-review-2026-11-18/candidate_review.json').read_text());base=prior['candidates'][0];goal=json.loads((R/'route_clear_candidate.json').read_text());r0=np.array(base['hand_rotation_in_knife']);t0=np.array(base['hand_root_in_knife_m']);q0=np.array(base['joint_rad']);r1=np.array(goal['hand_rotation_in_knife']);t1=np.array(goal['hand_root_in_knife_m']);q1=np.array(goal['joint_rad']);omega=Rotation.from_matrix(r1@r0.T).as_rotvec();limits=np.deg2rad(prior['effective_limits_deg']);x=np.r_[t0,np.zeros(3),q0];lo=np.r_[np.minimum(t0,t1)-.04,[-2.5]*3,limits[:,0]+.0001];hi=np.r_[np.maximum(t0,t1)+.04,[2.5]*3,limits[:,1]-.0001]
hulls={n:(vs[0],ConvexHull(vs[0]).equations) for n,vs in m.shapes.items()};hv=m.handle[0];he=ConvexHull(hv).equations;bv=m.blade[0];be=ConvexHull(bv).equations;targets=['right_rh_thumb_distal','right_rh_index_distal','right_rh_middle_distal','right_rh_ring_distal','right_rh_pinky_distal','right_rh_hand_base_link']
def state(z):
 r=Rotation.from_rotvec(z[3:6]).as_matrix()@r0;t=z[:3];links=m.hand.transforms(z[6:]);world={};sat=[];blade=[]
 for n,(v,eq) in hulls.items():
  l=links[n];br=r@l[:3,:3];bp=t+r@l[:3,3];vv=v@br.T+bp;world[n]=vv
  def gap(ov,oe):return max(float(((ov-bp)@br@eq[:,:3].T+eq[:,3]).min(0).max()),float((vv@oe[:,:3].T+oe[:,3]).min(0).max()))
  sat.append(gap(hv,he));blade.append(gap(bv,be))
 distances=np.array([convex_distance(world[n],hv)['distance_m'] for n in targets]);return r,world,np.array(sat),np.array(blade),distances
_,_,initialsat,_,initialgaps=state(x);allowed=np.full_like(initialsat,.00012);start=time.monotonic();prior_route=json.loads((R/'supported_surface_route.json').read_text());rows=prior_route['rows'];last=rows[-1];x=np.r_[last['hand_root_in_knife_m'],Rotation.from_matrix(np.array(last['hand_rotation_in_knife'])@r0.T).as_rotvec(),last['joint_rad']];status='completed';previous=x.copy()
class Deadline(Exception):pass
for frac in [f for f in np.linspace(0,1,31)[1:] if f>last['fraction']+1e-8]:
 goalx=np.r_[(1-frac)*t0+frac*t1,frac*omega,(1-frac)*q0+frac*q1];desired=(1-frac)*initialgaps+frac*.00018;desired[:3]=.00018;best={'cost':float('inf'),'x':x.copy()}
 def residual(z):
  if time.monotonic()-start>180:raise Deadline()
  r,w,s,b,d=state(z);res=np.r_[(d-desired)*1500,np.maximum(allowed-s,0)*7000,np.maximum(.002-b,0)*7000,(z[:3]-goalx[:3])*20,(z[3:6]-goalx[3:6])*.12,(z[6:]-goalx[6:])*.025,(z-previous)*.03];cost=float(res@res)
  if cost<best['cost']:best.update(cost=cost,x=z.copy())
  return res
 try:least_squares(residual,x,bounds=(lo,hi),max_nfev=65,diff_step=1e-4,ftol=1e-6,xtol=1e-7,gtol=1e-6)
 except Deadline:status='wall bound';break
 x=best['x'];r,w,s,b,d=state(x);overlap=max(overlap_radius(v,hv) for v in w.values());row={'fraction':float(frac),'hand_rotation_in_knife':r.tolist(),'hand_root_in_knife_m':x[:3].tolist(),'joint_rad':x[6:].tolist(),'gaps_m':dict(zip(targets,d.tolist())),'max_handle_overlap_m':overlap,'blade_gap_bound_m':float(b.min()),'goal_translation_error_m':float(np.linalg.norm(x[:3]-goalx[:3]))};rows.append(row);previous=x.copy();print('fraction',round(frac,3),'gaps mm',np.round(d*1000,2).tolist(),'overlap',overlap,'goal err',row['goal_translation_error_m'],flush=True)
 if overlap>.0001 or b.min()<.0019 or max(d[:3])>.0005:status='geometric gate exceeded';break
(R/'supported_surface_route_complete.json').write_text(json.dumps({'scope':'Offline sliding-contact route candidate on cooked shapes; not a native route or force-balanced proof','status':status,'wall_s':time.monotonic()-start,'rows':rows,'baseline':base,'goal':goal},indent=2));print(status,flush=True)
