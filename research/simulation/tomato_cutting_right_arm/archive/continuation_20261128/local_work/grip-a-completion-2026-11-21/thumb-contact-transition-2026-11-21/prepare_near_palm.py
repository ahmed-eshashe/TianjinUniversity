import json, numpy as np
from scipy.optimize import least_squares
from scipy.spatial.transform import Rotation
from cooked_model import Model,R,convex_distance,overlap_radius
from wrench_model import analyze
m=Model(); base=json.loads((R.parent/'cooked_candidate.json').read_text()); spec0=json.loads((R.parent/'cooked_wrench_hold_01.json').read_text());r=np.array(base['hand_rotation_in_knife']);t0=np.array(base['hand_root_in_knife_m']);q0=np.array(base['joint_rad']);a=m.audit(r,t0,q0)['right_rh_hand_base_link']['handle'];n=(np.array(a['a_m'])-a['b_m'])/a['distance_m'];names=['right_rh_thumb_distal']+['right_rh_'+f+'_distal' for f in ['index','middle','ring','pinky']]; jnames=['right_rh_thumb_cmc_yaw','right_rh_thumb_cmc_pitch']+['right_rh_'+f+'_mcp_pitch' for f in ['index','middle','ring','pinky']];limits=np.array([m.hand.kin.limits[x] for x in jnames]);rows=[]
for mm in [.5,1.,2.]:
 t=t0+n*mm/1000
 def residual(q):
  world=m.world(r,t,q);g=[]
  for name in names:
   ds=[(convex_distance(v,h)['distance_m'],v,h) for v in world[name] for h in m.handle];d,v,h=min(ds,key=lambda x:x[0]);signed=d-2*overlap_radius(v,h) if d<1e-7 else d;g.append((signed-.000005)*1000)
  return np.r_[g,(q-q0)*.005]
 sol=least_squares(residual,q0,bounds=(limits[:,0]+1e-6,limits[:,1]-1e-6),diff_step=1e-4,max_nfev=100,xtol=1e-10,ftol=1e-10,gtol=1e-10)
 p=json.loads(json.dumps(base));p.update(joint_rad=sol.x.tolist(),hand_root_in_knife_m=t.tolist(),geometry=m.audit(r,t,sol.x),scope='Near-palm initialized geometry candidate; not pickup or validated seating.')
 gaps=[p['geometry'][name]['handle']['distance_m'] for name in names];valid=all(1e-7<g<.00035 for g in gaps) and min(x['blade_gap_m'] for x in p['geometry'].values())>.002 and max(x['handle_overlap_radius_m'] for x in p['geometry'].values())<1e-6
 row=dict(offset_mm=mm,geometry_valid=valid,gaps=gaps,palm_gap_m=p['geometry']['right_rh_hand_base_link']['handle']['distance_m'],joint_rad=sol.x.tolist())
 (R/('near_palm_'+str(mm).replace('.','p')+'_candidate.json')).write_text(json.dumps(p,indent=2))
 if valid:
  audit=analyze(m,p,part_min=[0,.5,.5,.5,.5,.5]);row['force_audit']=audit
  if audit['cases'][0]['feasible']:
   K=np.array(p['cutting_pose']);root=K[:3,:3]@t+K[:3,3];rot=K[:3,:3]@r;arm,pe,re=m.hand.kin.solve(root+rot@np.array([0,0,.065]),rot,np.array(spec0['arm_rad']));row.update(arm_position_error_m=float(pe),arm_rotation_error_rad=float(re));spec=dict(spec0);tag='near_palm_hold_'+str(mm).replace('.','p')+'_35';spec.update(tag=tag,arm_rad=np.array(arm).tolist(),joint_rad=sol.x.tolist(),hand_command=audit['cases'][0]['hand_command'],geometry_gate_pass=False,scope='Initialized nearby five-digit hold without palm support. Not full pickup or seating.');(R/(tag+'.json')).write_text(json.dumps(spec,indent=2));(R/(tag+'_candidate.json')).write_text(json.dumps(p,indent=2))
 rows.append(row);print(json.dumps(row),flush=True)
(R/'near_palm_candidate_audit.json').write_text(json.dumps(rows,indent=2))
