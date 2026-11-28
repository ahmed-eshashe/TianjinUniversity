import json,numpy as np
from scipy.optimize import least_squares
from scipy.spatial.transform import Rotation
from cooked_model import Model,R,convex_distance,overlap_radius
from wrench_model import analyze
m=Model();base=json.loads((R.parent/'route_clear_candidate.json').read_text());s=json.loads((R.parent/'route_supported_load_06.json').read_text());r=np.array(base['hand_rotation_in_knife']);t0=np.array(base['hand_root_in_knife_m']);q0=np.array(base['joint_rad']);a=m.audit(r,t0,q0)['right_rh_hand_base_link']['handle'];n=(np.array(a['a_m'])-a['b_m'])/a['distance_m'];K=np.eye(4);K[:3,:3]=Rotation.from_quat(s['knife_pose_xyzw'][3:]).as_matrix();K[:3,3]=s['knife_pose_xyzw'][:3];base['cutting_pose']=K.tolist();names=['right_rh_'+f+'_distal' for f in ['thumb','index','middle','pinky']];jnames=['right_rh_thumb_cmc_yaw','right_rh_thumb_cmc_pitch']+['right_rh_'+f+'_mcp_pitch' for f in ['index','middle','ring','pinky']];lim=np.array([m.hand.kin.limits[j] for j in jnames]);rows=[]
for mm in [0.,.5,1.,2.]:
 t=t0+n*mm/1000
 def signed(vs):
  ds=[(convex_distance(v,h)['distance_m'],v,h) for v in vs for h in m.handle];d,v,h=min(ds,key=lambda x:x[0]);return d-2*overlap_radius(v,h) if d<1e-8 else d
 def fun(q):
  world=m.world(r,t,q);res=[(signed(world[name])-.000005)*1000 for name in names];res.extend(1000*max(0.,.000005-signed(vs)) for name,vs in world.items() if name not in names and name!='right_rh_hand_base_link');return np.r_[res,(q-q0)*.005]
 sol=least_squares(fun,q0,bounds=(lim[:,0]+1e-6,lim[:,1]-1e-6),diff_step=1e-4,max_nfev=100,xtol=1e-10,ftol=1e-10,gtol=1e-10);p=dict(base,hand_root_in_knife_m=t.tolist(),joint_rad=sol.x.tolist(),geometry=m.audit(r,t,sol.x));a=p['geometry'];gaps=[a[name]['handle']['distance_m'] for name in names];valid=all(1e-7<g<.00035 for g in gaps) and max(v['handle_overlap_radius_m'] for v in a.values())<1e-6 and min(v['blade_gap_m'] for v in a.values())>.002;row=dict(offset_mm=mm,geometry_gate=valid,gaps_m=gaps,palm_gap_m=a['right_rh_hand_base_link']['handle']['distance_m'],candidate=p)
 if valid:
  row['wrench']=analyze(m,p,part_min=[0,.5,.5,.5,0,.5]);grav=row['wrench']['cases'][0]
  if grav['feasible']:
   rot=K[:3,:3]@r;root=K[:3,:3]@t+K[:3,3];arm,pe,re=m.hand.kin.solve(root+rot@np.array([0,0,.065]),rot,np.array(s['arm_rad']));row.update(arm_rad=arm.tolist(),position_error_m=pe,rotation_error_rad=re)
 rows.append(row);print(mm,valid,'palm_mm',row['palm_gap_m']*1000,'gravity',row.get('wrench',{}).get('cases',[{}])[0],flush=True)
(R/'near_supported_wrap_candidates.json').write_text(json.dumps(rows,indent=2))
