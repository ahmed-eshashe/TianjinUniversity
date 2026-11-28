"""Offline continuation retaining thumb, index, middle and pinky contact topology."""
import json,time,numpy as np
from scipy.spatial.transform import Rotation
from scipy.optimize import least_squares
from cooked_model import Model,R,convex_distance,overlap_radius
from wrench_model import analyze
m=Model();P=R.parent.parent/'demonstration-pilot-run-2026-11-18/recording_pilot_medium_face0_00_on';st=json.loads((P/'result.json').read_text())['last'];ids=json.loads((P/'joint_names.json').read_text())['actor_indices'];q0=np.array([st['q'][i] for i in ids[7:]])
def mat(p):
 a=np.eye(4);a[:3,:3]=Rotation.from_quat(p[3:]).as_matrix();a[:3,3]=p[:3];return a
K0=mat(st['knife_pose']);T0=np.linalg.inv(K0)@mat(st['hand_pose']);r0=T0[:3,:3];t0=T0[:3,3];recruit=json.loads((R/'recruitment_screen.json').read_text());q0[5]=next(x for x in recruit['candidates'] if x['finger']=='pinky')['contact_q'];g=json.loads((R.parent/'palm-first-transfer-2026-11-21/near_supported_elevated_candidates.json').read_text())[3]['candidate'];r1=np.array(g['hand_rotation_in_knife']);t1=np.array(g['hand_root_in_knife_m']);q1=np.array(g['joint_rad']);K=np.array(g['cutting_pose']);omega=Rotation.from_matrix(r1@r0.T).as_rotvec();names=['right_rh_'+f+'_distal' for f in ['thumb','index','middle','pinky']];jn=['right_rh_thumb_cmc_yaw','right_rh_thumb_cmc_pitch']+['right_rh_'+f+'_mcp_pitch' for f in ['index','middle','ring','pinky']];limits=np.array([m.hand.kin.limits[n] for n in jn]);x=np.r_[np.zeros(3),t0*100,q0];rows=[];started=time.time()
def decode(x):return Rotation.from_rotvec(x[:3]).as_matrix()@r0,x[3:6]/100,x[6:]
def gap(vs,hs):
 ds=[(convex_distance(v,h)['distance_m'],v,h) for v in vs for h in hs];d,v,h=min(ds,key=lambda x:x[0]);return d-2*overlap_radius(v,h) if d<1e-8 else d
for frac in np.linspace(0,1,21):
 guide=np.r_[frac*omega,100*((1-frac)*t0+frac*t1),(1-frac)*q0+frac*q1];prev=x.copy()
 def fun(z):
  rr,tt,qq=decode(z);world=m.world(rr,tt,qq);res=[10000*(gap(world[n],m.handle)-.00005) for n in names]
  res.extend(10000*max(0,.00005-gap(vs,m.handle)) for n,vs in world.items() if n not in names)
  res.extend(5000*max(0,.002-gap(vs,m.blade)) for vs in world.values());res.extend(2*(z[:6]-guide[:6]));res.extend(.05*(z[6:]-guide[6:]));res.extend(.02*(z-prev));return res
 lo=np.r_[guide[:3]-.2,guide[3:6]-.6,limits[:,0]+1e-5];hi=np.r_[guide[:3]+.2,guide[3:6]+.6,limits[:,1]-1e-5];sol=least_squares(fun,np.clip(x,lo+1e-8,hi-1e-8),bounds=(lo,hi),diff_step=1e-4,max_nfev=80,ftol=1e-8,xtol=1e-8,gtol=1e-8);x=sol.x;rr,tt,qq=decode(x);a=m.audit(rr,tt,qq);gaps=[a[n]['handle']['distance_m'] for n in names];valid=bool(max(gaps)<.00035 and min(gaps)>1e-7 and max(v['handle_overlap_radius_m'] for v in a.values())<1e-6 and min(v['blade_gap_m'] for v in a.values())>.002);p=dict(hand_rotation_in_knife=rr.tolist(),hand_root_in_knife_m=tt.tolist(),joint_rad=qq.tolist(),cutting_pose=K.tolist(),geometry=a);row=dict(fraction=float(frac),geometry_gate=valid,palm_gap_m=a['right_rh_hand_base_link']['handle']['distance_m'],candidate=p,translation_to_guide_m=float(np.linalg.norm(tt-guide[3:6]/100)))
 if valid:
  try:row['wrench']=analyze(m,p,part_min=[0,.5,.5,.5,0,.5])
  except Exception as e:row['wrench_error']=repr(e)
 rows.append(row);(R/'connection_route.json').write_text(json.dumps(dict(scope='Offline candidate from recorded pickup plus planned pinky contact, NOT live-state qualification or native proof.',nodes=rows,wall_s=time.time()-started,initial_relative_pose=T0.tolist(),target=g),indent=2));print(round(frac,2),'geom',valid,'palm_mm',round(row['palm_gap_m']*1000,2),'gravity',row.get('wrench',{}).get('cases',[{}])[0].get('feasible'),flush=True)
 if not valid:break
