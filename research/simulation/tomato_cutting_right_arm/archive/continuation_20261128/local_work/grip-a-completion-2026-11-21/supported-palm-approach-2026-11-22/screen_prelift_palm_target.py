"""Offline alternative acquisition targets; NEVER execute from the current lifted reference."""
import json,numpy as np
from scipy.optimize import least_squares,linprog
from scipy.spatial.transform import Rotation
from cooked_model import Model,R,W,convex_distance,overlap_radius
from wrench_model import build,PARTS,CAPS,STIFF
m=Model();base=json.loads((R.parent/'palm-first-transfer-2026-11-21/near_supported_elevated_candidates.json').read_text())[3]['candidate'];rr=np.array(base['hand_rotation_in_knife']);tt=np.array(base['hand_root_in_knife_m']);q0=np.array(base['joint_rad']);a=m.audit(rr,tt,q0)['right_rh_hand_base_link']['handle'];toward=(np.array(a['b_m'])-a['a_m'])/a['distance_m'];tt=tt+toward*(a['distance_m']-.00005);names=['right_rh_'+f+'_distal' for f in ['thumb','index','middle','ring']];jointnames=['right_rh_thumb_cmc_yaw','right_rh_thumb_cmc_pitch']+['right_rh_'+f+'_mcp_pitch' for f in ['index','middle','ring','pinky']];limits=np.array([m.hand.kin.limits[n] for n in jointnames]);candidates=[]
def signed(vs,hs):
 ds=[(convex_distance(v,h)['distance_m'],v,h) for v in vs for h in hs];d,v,h=min(ds,key=lambda x:x[0]);return d-2*overlap_radius(v,h) if d<1e-8 else d
for seed_ring in [.8,1.1,1.35,1.55]:
 seed=q0.copy();seed[4]=seed_ring;seed[5]=1.595
 def fun(q):
  world=m.world(rr,tt,q);res=[1000*(signed(world[n],m.handle)-.00005) for n in names]
  res.extend(10000*min(0.,signed(vs,m.handle)-.00002) for n,vs in world.items() if n not in names and n!='right_rh_hand_base_link');return np.r_[res,.002*(q-q0)]
 sol=least_squares(fun,seed,bounds=(limits[:,0]+1e-5,limits[:,1]-1e-5),diff_step=1e-4,max_nfev=140,ftol=1e-10,xtol=1e-10,gtol=1e-10);q=sol.x;a=m.audit(rr,tt,q);norms=[]
 for n in names:
  c=a[n]['handle'];norms.append((np.array(c['a_m'])-c['b_m'])/max(c['distance_m'],1e-12))
 world=m.world(rr,tt,q);bad=[]
 for i,n in enumerate(names):
  for other in names[i+1:]:
   ov=max(overlap_radius(v,h) for v in world[n] for h in world[other])
   if ov>1e-6:bad.append([n,other,ov])
 valid=bool(all(.00001<a[n]['handle']['distance_m']<.0001 for n in names) and a['right_rh_hand_base_link']['handle']['distance_m']<.0001 and max(x['handle_overlap_radius_m'] for x in a.values())<1e-6 and min(x['blade_gap_m'] for x in a.values())>.002 and norms[0]@norms[1]<-.5 and not bad);c=dict(hand_rotation_in_knife=rr.tolist(),hand_root_in_knife_m=tt.tolist(),joint_rad=q.tolist(),geometry=a);row=dict(seed_ring=seed_ring,geometry_gate=valid,thumb_index_opposition=float(norms[0]@norms[1]),candidate=c,cross_distal_intersections=bad);candidates.append(row);print('candidate',seed_ring,valid,'q',q.tolist(),'palm',a['right_rh_hand_base_link']['handle']['distance_m'],flush=True)
 if valid:break
(R/'prelift_palm_target_candidates.json').write_text(json.dumps(dict(scope='Offline palm+thumb/index/middle/ring target search. Not a trajectory, native grip, or authorised bypass of current retention reference.',candidates=candidates),indent=2))
if not candidates[-1]['geometry_gate']:raise SystemExit('No target passes geometry')
c=candidates[-1]['candidate'];q=np.array(c['joint_rad']);run=R.parent/'ring-support-stability-2026-11-22/closer_ring_repeat_54';trajectory=json.loads((run/'trajectory.json').read_text());rest=next(x for x in reversed(trajectory) if x['phase']=='settle');K=np.eye(4);K[:3,:3]=Rotation.from_quat(rest['knife_pose'][3:]).as_matrix();K[:3,3]=rest['knife_pose'][:3];board=json.loads((W/'scene_config.json').read_text())['board_world_bounds'][1][2];pivot=np.array([-.0860033812,.0076461609,.001586524]);pivot_world=K[:3,:3]@pivot+K[:3,3];ids=json.loads((run/'joint_names.json').read_text())['actor_indices'];armseed=np.array(rest['q'])[ids[:7]];cases=[]
for roll in range(-90,91,15):
 kk=K.copy();kk[:3,:3]=K[:3,:3]@Rotation.from_euler('x',roll,degrees=True).as_matrix();kk[:3,3]=pivot_world-kk[:3,:3]@pivot;kv=np.concatenate(m.handle+m.blade)@kk[:3,:3].T+kk[:3,3];kk[2,3]+=board-kv[:,2].min();handworld={n:[v@kk[:3,:3].T+kk[:3,3] for v in vs] for n,vs in world.items()};boardgap=min(float(v[:,2].min()-board) for vs in handworld.values() for v in vs);hr=kk[:3,:3]@rr;hp=kk[:3,:3]@tt+kk[:3,3];arm,pe,re=m.hand.kin.solve(hp+hr@np.array([0,0,.065]),hr,armseed);corridor=bool(abs(arm[5])<=.9 and arm[1]<=1.9);candidate=dict(c,cutting_pose=kk.tolist());b=build(m,candidate);A,T,G,P,g,qq=[b[k] for k in ['A','T','G','P','g','q']];hi=np.minimum(CAPS,STIFF*(limits[:,1]-qq));lo=np.maximum(-CAPS,STIFF*(limits[:,0]-qq));normal_caps=np.array([4.,8.,4.,4.,4.,4.]);mins=np.array([.3,.3,.3,.3,.3,0]);sol=linprog(np.ones(A.shape[1]),A_eq=A,b_eq=-np.r_[g,[0,0,0]],A_ub=np.r_[T,-T,P@G,-P@G],b_ub=np.r_[hi,-lo,normal_caps,-mins],bounds=(0,None),method='highs');row=dict(roll_from_actual_rest_deg=roll,knife_world=kk.tolist(),minimum_hand_board_gap_m=boardgap,ik_position_error_m=pe,ik_rotation_error_rad=re,arm_q=arm.tolist(),original_wrist_shoulder_corridor=corridor,gravity_support_model_feasible=bool(sol.success),endpoint_screen_passed=bool(boardgap>.001 and pe<.0002 and re<.002 and corridor and sol.success));cases.append(row);print('roll',roll,'board_mm',boardgap*1000,'IK',pe,re,'corridor',corridor,'gravity',sol.success,flush=True)
(R/'grounded_palm_target_screen.json').write_text(json.dumps(dict(scope='Hypothetical knife rolls supported on the unchanged board, with no artificial elevation. Offline endpoints only; NOT a rolling/contact-preserving acquisition path, full-body collision certificate, or native validation.',candidate=c,cases=cases,training=False),indent=2))
