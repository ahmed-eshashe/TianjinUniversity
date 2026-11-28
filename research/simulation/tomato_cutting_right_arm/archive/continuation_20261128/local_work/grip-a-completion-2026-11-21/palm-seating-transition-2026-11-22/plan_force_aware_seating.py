"""Isolated fixed-knife-angle seating planner after a separately checked rolled endpoint."""
import json,time,numpy as np
from scipy.optimize import least_squares
from scipy.spatial.transform import Rotation
from transition_checks import m,R,OLD,check_pose,limits,convex_distance,overlap_radius
selected=next(x for x in json.loads((R/'placement_offset_screen.json').read_text()) if x['offset_xy_m']==[0,.05]);assert selected['audit']['passed'],'Rejected predecessor';c0=selected['candidate'];target=json.loads((OLD/'qualified_family_315.json').read_text())['candidate'];r0=np.array(c0['hand_rotation_in_knife']);t0=np.array(c0['hand_root_in_knife_m']);q0=np.array(c0['joint_rad']);r1=np.array(target['hand_rotation_in_knife']);t1=np.array(target['hand_root_in_knife_m']);q1=np.array(target['joint_rad']);K=np.array(c0['cutting_pose']);omega=Rotation.from_matrix(r1@r0.T).as_rotvec();x=np.r_[np.zeros(3),t0*100,q0];seed=selected['audit']['arm_q'];names=['right_rh_'+f+'_distal' for f in ['thumb','index','middle','ring']];rows=[]
def signed(vs):
 d,v,h=min([(convex_distance(v,h)['distance_m'],v,h) for v in vs for h in m.handle],key=lambda z:z[0]);return d-2*overlap_radius(v,h) if d<1e-8 else d
def decode(z):return Rotation.from_rotvec(z[:3]).as_matrix()@r0,z[3:6]/100,z[6:]
from thumb_redundancy import recover
prior=json.loads((R/'seating_route.json').read_text());rows=[n for n in prior['nodes'] if n['audit']['passed']]
fixed=next(n for n in json.loads((R/'thumb_contact_sweep.json').read_text()) if n['delta_yaw_rad']==.05 and n.get('full_audit',{}).get('passed'))
rows.append(dict(fraction=.25,candidate=fixed['candidate'],audit=fixed['full_audit'],recovery_from='thumb_contact_sweep.json +0.05 rad yaw with pitch refit'))
c=rows[-1]['candidate'];x=np.r_[Rotation.from_matrix(np.array(c['hand_rotation_in_knife'])@r0.T).as_rotvec(),100*np.array(c['hand_root_in_knife_m']),c['joint_rad']];seed=rows[-1]['audit']['arm_q']
for f in np.linspace(0,1,9)[len(rows):]:
 guide=np.r_[f*omega,100*((1-f)*t0+f*t1),(1-f)*q0+f*q1];prev=x.copy()
 def fun(z):
  r,t,q=decode(z);w=m.world(r,t,q);res=[10000*(signed(w[n])-.00005) for n in names];res.extend(10000*min(0,signed(vs)-.00002) for n,vs in w.items() if n not in names);res.extend(10000*max(0,.0012-min((v@K[:3,:3].T+K[:3,3])[:,2].min() for v in vs)) for vs in w.values());res.extend(10000*max(0,.002-min(convex_distance(v,h)['distance_m'] for v in vs for h in m.blade)) for vs in w.values());return np.r_[res,2*(z[:6]-guide[:6]),.05*(z[6:]-guide[6:]),.01*(z-prev)]
 lo=np.r_[guide[:3]-.12,guide[3:6]-.4,limits[:,0]+1e-5];hi=np.r_[guide[:3]+.12,guide[3:6]+.4,limits[:,1]-1e-5];sol=least_squares(fun,np.clip(x,lo+1e-7,hi-1e-7),bounds=(lo,hi),diff_step=1e-4,max_nfev=100,ftol=1e-9,xtol=1e-9,gtol=1e-9);x=sol.x;r,t,q=decode(x);c=dict(hand_rotation_in_knife=r.tolist(),hand_root_in_knife_m=t.tolist(),joint_rad=q.tolist(),cutting_pose=K.tolist());a=check_pose(c,seed);recovery=[];nominal=a
 if not a['passed'] and a.get('actual_hand_geometry_passed') and not a.get('force',{}).get('feasible'):
  cc,aa,recovery=recover(c,a['arm_q'])
  if cc is not None:c=cc;a=aa;x[6:]=np.array(c['joint_rad'])
 rows.append(dict(fraction=float(f),candidate=c,audit=a,nominal_audit=nominal,thumb_recovery_trials=recovery));print('seat',f,a['passed'],'palm',a.get('actual_palm_gap_m'),'force',a.get('force',{}).get('feasible'),flush=True);(R/'force_aware_seating_route.json').write_text(json.dumps(dict(scope='Offline seating endpoints; no native execution, no new retention reference, no training.',nodes=rows,complete=False),indent=2));
 if not a['passed']:break
 seed=a['arm_q']
d=json.loads((R/'force_aware_seating_route.json').read_text());d['complete']=bool(rows[-1]['fraction']==1 and all(x['audit']['passed'] for x in rows) and rows[-1]['audit'].get('actual_palm_gap_m',1)<.0001);(R/'force_aware_seating_route.json').write_text(json.dumps(d,indent=2))
