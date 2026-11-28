"""Shift contact locations on handle while retaining all original acceptance limits."""
import json,numpy as np
from scipy.optimize import least_squares,linprog
from scipy.spatial.transform import Rotation
from cooked_model import Model,R,convex_distance,overlap_radius
from wrench_model import build,CAPS,STIFF
m=Model();family=json.loads((R/'alternative_grasp_families.json').read_text());base=next(x['candidate'] for x in family if x['hand_roll_about_handle_deg']==90);rr=np.array(base['hand_rotation_in_knife']);tt=np.array(base['hand_root_in_knife_m']);q0=np.array(base['joint_rad']);pivot=np.concatenate(m.handle).mean(0);stable=json.loads((R/'stable_rest_orientations.json').read_text())['orientations'][3];kr=np.array(stable['rotation']);kp=np.array([-.1,-.82,0.])-kr@pivot;kp[2]=-min((np.concatenate(m.handle+m.blade)@kr.T)[:,2]);K=np.eye(4);K[:3,:3]=kr;K[:3,3]=kp;names=['right_rh_hand_base_link']+['right_rh_'+f+'_distal' for f in ['thumb','index','middle','ring']];jn=['right_rh_thumb_cmc_yaw','right_rh_thumb_cmc_pitch']+['right_rh_'+f+'_mcp_pitch' for f in ['index','middle','ring','pinky']];lim=np.array([m.hand.kin.limits[n] for n in jn]);rows=[]
def signed(vs):
 d,v,h=min([(convex_distance(v,h)['distance_m'],v,h) for v in vs for h in m.handle],key=lambda a:a[0]);return d-2*overlap_radius(v,h) if d<1e-8 else d
for angle in [90,80,100]:
 rot=Rotation.from_euler('x',angle-90,degrees=True).as_matrix();r=rot@rr
 for shift in [-.01,-.02,-.03]:
  t0=pivot+rot@(tt-pivot);t0[0]+=shift
  def residual(x):
   t=t0+np.r_[0,x[:2]/1000];q=x[2:];w=m.world(r,t,q);res=[1000*(signed(w[n])-.00005) for n in names];res.extend(1000*min(0,signed(vs)-.00002) for n,vs in w.items() if n not in names)
   res.extend(2000*min(0,min((v@kr.T+kp)[:,2].min() for v in vs)-.0011) for vs in w.values());return np.r_[res,.0001*x[:2],.0001*(q-q0)]
  sol=least_squares(residual,np.r_[np.zeros(2),q0],bounds=(np.r_[[-15]*2,lim[:,0]+1e-5],np.r_[[15]*2,lim[:,1]-1e-5]),max_nfev=100,diff_step=1e-4,ftol=1e-8,xtol=1e-8,gtol=1e-8);t=t0+np.r_[0,sol.x[:2]/1000];q=sol.x[2:];a=m.audit(r,t,q);w=m.world(r,t,q);gap=min((v@kr.T+kp)[:,2].min() for vs in w.values() for v in vs);valid=bool(all(.00001<a[n]['handle']['distance_m']<.0001 for n in names) and max(x['handle_overlap_radius_m'] for x in a.values())<1e-6 and min(x['blade_gap_m'] for x in a.values())>.002 and gap>.001);c=dict(hand_rotation_in_knife=r.tolist(),hand_root_in_knife_m=t.tolist(),joint_rad=q.tolist(),geometry=a);force=False
  if valid:
   b=build(m,dict(c,cutting_pose=K.tolist()));A,T,G,P,g,qq=[b[k] for k in ['A','T','G','P','g','q']];hi=np.minimum(CAPS,STIFF*(lim[:,1]-qq));lo=np.maximum(-CAPS,STIFF*(lim[:,0]-qq));lp=linprog(np.ones(A.shape[1]),A_eq=A,b_eq=-np.r_[g,[0,0,0]],A_ub=np.r_[T,-T,P@G,-P@G],b_ub=np.r_[hi,-lo,[4,8,4,4,4,4],[-.3,-.3,-.3,-.3,-.3,0]],bounds=(0,None),method='highs');force=bool(lp.success)
  row=dict(angle_deg=angle,axial_shift_m=shift,hand_geometry_and_board_passed=valid,gravity_feasible=force,hand_board_gap_m=float(gap),candidate=c,knife_world=K.tolist());rows.append(row);print(angle,shift,'geometry',valid,'gravity',force,'boardmm',gap*1000,'contactmm',[a[n]['handle']['distance_m']*1000 for n in names],flush=True);(R/'contact_placement_refinement.json').write_text(json.dumps(rows,indent=2))
