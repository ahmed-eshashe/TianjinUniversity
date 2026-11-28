"""Offline supported-contact continuation. No simulator, scene edits or training."""
import json,time
import numpy as np
from scipy.optimize import least_squares
from scipy.spatial.transform import Rotation
from cooked_model import Model,R,convex_distance,overlap_radius
from wrench_model import analyze
m=Model();p=json.loads((R/'thumb_feature_close_candidate.json').read_text());s=json.loads((R/'thumb_feature_hold_32b.json').read_text());r0=np.array(p['hand_rotation_in_knife']);t0=np.array(p['hand_root_in_knife_m']);q0=np.array(p['joint_rad']);K=np.eye(4);K[:3,:3]=Rotation.from_quat(s['knife_pose_xyzw'][3:]).as_matrix();K[:3,3]=s['knife_pose_xyzw'][:3];p['cutting_pose']=K.tolist();links=m.hand.transforms(q0)
parts=['thumb','index','middle','ring','pinky'];names=['right_rh_'+f+'_distal' for f in parts];jnames=['right_rh_thumb_cmc_yaw','right_rh_thumb_cmc_pitch']+['right_rh_'+f+'_mcp_pitch' for f in parts[1:]];limits=np.array([m.hand.kin.limits[n] for n in jnames]);anchors=[]
for name in names[:2]:
 d=p['geometry'][name]['handle'];a=np.array(d['a_m']);l=links[name];local=(r0@l[:3,:3]).T@(a-t0-r0@l[:3,3]);anchors.append((local,a))
def decode(x):return Rotation.from_rotvec(x[:3]).as_matrix()@r0,t0+x[3:6]*.01,x[6:]
def gap(vs,shapes):
 ds=[(convex_distance(v,h)['distance_m'],v,h) for v in vs for h in shapes];d,v,h=min(ds,key=lambda z:z[0]);return d-2*overlap_radius(v,h) if d<1e-8 else d
previous_route=json.loads((R/'palm_first_route_v3.json').read_text());rows=previous_route['nodes'][:30];last=rows[-1]['candidate'];x=np.r_[Rotation.from_matrix(np.array(last['hand_rotation_in_knife'])@r0.T).as_rotvec(),(np.array(last['hand_root_in_knife_m'])-t0)/.01,last['joint_rad']];startgap=rows[-1]['palm_gap_m'];started=time.time()
for target_gap in np.r_[np.arange(startgap-.001,.0002,-.001),.00015]:
 prev=x.copy()
 rr,tt,qq=decode(prev);aa=m.audit(rr,tt,qq);lls=m.hand.transforms(qq);anchors=[]
 for name in names[:2]:
  pt=np.array(aa[name]['handle']['a_m']);ll=lls[name];local=(rr@ll[:3,:3]).T@(pt-tt-rr@ll[:3,3]);anchors.append((local,pt))
 def fun(x):
  r,t,q=decode(x);world=m.world(r,t,q);ls=m.hand.transforms(q);res=[]
  for name,(local,target) in zip(names[:2],anchors):res.extend(1000*(t+r@(ls[name][:3,:3]@local+ls[name][:3,3])-target))
  for name in names:res.append(20000*(gap(world[name],m.handle)-p['geometry'][name]['handle']['distance_m']))
  res.append(1000*(gap(world['right_rh_hand_base_link'],m.handle)-target_gap))
  for name in world:
   if name not in names and name!='right_rh_hand_base_link':res.append(20000*max(0.,.00002-gap(world[name],m.handle)))
  res.extend(.015*(x-prev));return res
 lower=np.r_[prev[:3]-.10,prev[3:6]-.7,np.maximum(limits[:,0]+1e-5,prev[6:]-.15)];upper=np.r_[prev[:3]+.10,prev[3:6]+.7,np.minimum(limits[:,1]-1e-5,prev[6:]+.15)]
 sol=least_squares(fun,prev,bounds=(lower,upper),diff_step=1e-4,max_nfev=120,ftol=1e-9,xtol=1e-9,gtol=1e-9);x=sol.x;r,t,q=decode(x);a=m.audit(r,t,q);normals=[]
 for name in names:
  d=a[name]['handle'];n=(np.array(d['a_m'])-d['b_m'])/max(d['distance_m'],1e-12);normals.append(n)
 dots=[float(normals[0]@n) for n in normals[1:]];res=fun(x);valid=bool(max(abs(np.array(res[:6])))<.05 and max(abs(np.array(res[6:12])))<.05 and max(v['handle_overlap_radius_m'] for v in a.values())<1e-6 and min(v['blade_gap_m'] for v in a.values())>.002 and min(dots)<-.5)
 candidate=dict(p,hand_rotation_in_knife=r.tolist(),hand_root_in_knife_m=t.tolist(),joint_rad=q.tolist(),geometry=a)
 row=dict(node=len(rows)+1,target_palm_gap_m=float(target_gap),palm_gap_m=a['right_rh_hand_base_link']['handle']['distance_m'],geometry_gate=valid,residual_mm=res[:12],opposition_dots=dots,candidate=candidate)
 if valid:
  try:row['wrench']=analyze(m,candidate,part_min=[0,.5,.5,.5,.5,.5])
  except ValueError as e:row['wrench_error']=str(e)
 rows.append(row);(R/'palm_first_route_v4.json').write_text(json.dumps(dict(scope='Offline locally rolling support path only. Thumb/index anchors refreshed from each accepted witness; each step retains <=50 micrometre anchor error. No simulator attachments.',start=p,nodes=rows,wall_s=time.time()-started,training=False),indent=2));print('NODE',row['node'],'gap_mm',round(row['palm_gap_m']*1000,3),'geometry',valid,'opposition',dots,'gravity',row.get('wrench',{}).get('cases',[{}])[0].get('feasible'),flush=True)
 if not valid:break
