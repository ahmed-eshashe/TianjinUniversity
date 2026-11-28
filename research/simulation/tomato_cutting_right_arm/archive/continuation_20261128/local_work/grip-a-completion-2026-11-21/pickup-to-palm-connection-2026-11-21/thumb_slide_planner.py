"""Small thumb-only preparation step, screened on the live supported grip."""
import numpy as np
from scipy.optimize import least_squares
from scipy.spatial import ConvexHull
from scipy.spatial.transform import Rotation
from cooked_model import Model,convex_distance,overlap_radius
from recruitment_planner import RecruitmentPlanner
class ThumbSlidePlanner:
 def __init__(self):self.model=Model()
 def plan(self,state,hand_q,advance_m=.002):
  m=self.model;q=np.array(hand_q);K=RecruitmentPlanner.matrix(state['knife_pose']);H=RecruitmentPlanner.matrix(state['hand_pose']);T=np.linalg.inv(K)@H;rr=T[:3,:3];tt=T[:3,3];cs=[c for c in state['contacts'] if c['part']=='thumb'];assert cs,'No loaded thumb';weights=np.array([c['force_N'] for c in cs]);world_point=np.average(np.array([c['point'] for c in cs]),axis=0,weights=weights);poses=dict(zip(state['body_names'],state['body_poses']));bp=poses['right_rh_thumb_distal'];local=Rotation.from_quat(bp[3:]).as_matrix().T@(world_point-np.array(bp[:3]));xref=float((K[:3,:3].T@(world_point-K[:3,3]))[0]);he=ConvexHull(m.handle[0]).equations;limits=np.array([m.hand.kin.limits[n] for n in ['right_rh_thumb_cmc_yaw','right_rh_thumb_cmc_pitch']]);prev=q[:2].copy();rows=[]
  def state_for(z):
   qq=q.copy();qq[:2]=z;ls=m.hand.transforms(qq);l=ls['right_rh_thumb_distal'];pt=tt+rr@(l[:3,:3]@local+l[:3,3]);world=m.world(rr,tt,qq);ds=[(convex_distance(v,h)['distance_m'],v,h) for v in world['right_rh_thumb_distal'] for h in m.handle];d,v,h=min(ds,key=lambda x:x[0]);signed=d-2*overlap_radius(v,h) if d<1e-8 else d;return qq,pt,world,signed
  for shift in np.linspace(0,advance_m,9):
   def fun(z):
    qq,pt,w,gap=state_for(z);return np.r_[(gap-.00005)*1000,(pt[0]-xref-shift)*1000,.002*(z-prev)]
   sol=least_squares(fun,prev,bounds=(limits[:,0]+1e-5,limits[:,1]-1e-5),diff_step=1e-4,max_nfev=100,ftol=1e-10,xtol=1e-10,gtol=1e-10);qq,pt,world,gap=state_for(sol.x);moving={n:vs for n,vs in world.items() if 'thumb' in n};blade=min(convex_distance(v,h)['distance_m'] for vs in moving.values() for v in vs for h in m.blade);ov=max(overlap_radius(v,h) for vs in moving.values() for v in vs for h in m.handle);bad=[]
   for name,vs in moving.items():
    for other,ovs in world.items():
     if 'thumb' in other or other=='right_rh_hand_base_link':continue
     x=max(overlap_radius(a,b) for a in vs for b in ovs)
     if x>1e-6:bad.append(dict(a=name,b=other,overlap_m=x))
   boundary=float(np.max(he[:,:3]@pt+he[:,3]));valid=bool(abs(gap-.00005)<.00001 and abs(pt[0]-xref-shift)<.00005 and -.000001<=boundary<=.0002 and blade>.002 and ov<1e-6 and not bad);row=dict(advance_m=float(shift),joint_rad=qq.tolist(),material_point_knife=pt.tolist(),contact_gap_m=float(gap),material_boundary_m=boundary,blade_gap_m=float(blade),max_overlap_m=float(ov),cross_digit_intersections=bad,geometry_gate=valid);rows.append(row);prev=sol.x
   if not valid:break
  passed=all(x['geometry_gate'] for x in rows) and len(rows)==9 and np.max(np.abs(np.array(rows[0]['joint_rad'])[:2]-q[:2]))<.01
  return dict(scope='Offline material-point thumb slide at actual supported hand/knife pose; other digits fixed. No native motion or physics change.',passed=bool(passed),requested_advance_m=advance_m,initial_contact_x_m=xref,rows=rows)
