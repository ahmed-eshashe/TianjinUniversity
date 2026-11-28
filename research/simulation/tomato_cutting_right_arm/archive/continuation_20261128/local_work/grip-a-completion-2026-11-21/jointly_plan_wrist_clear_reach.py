import json,time,numpy as np
from scipy.optimize import least_squares
from scipy.spatial.transform import Rotation
from cooked_model import Model,R,PALM_OFFSET
m=Model();kin=m.hand.kin;kin.upper[1]=min(kin.upper[1],1.9);kin.upper[3]=min(kin.upper[3],2.2);kin.lower[-2:]=np.maximum(kin.lower[-2:],-.85);kin.upper[-2:]=np.minimum(kin.upper[-2:],.85);route=json.loads((R/'supported_surface_route_complete.json').read_text());nodes=[route['baseline']]+route['rows'];base=json.loads((R.parent/'grip-a-contact-establishment-2026-11-21/endpoint_baseline.json').read_text());end=json.loads((R/'route_clear_hold_05.json').read_text());hc=(m.handle[0].min(0)+m.handle[0].max(0))/2;chosen=[nodes[i] for i in [0,10,20,30]];rs=[np.array(p['hand_rotation_in_knife']) for p in chosen];ts=[np.array(p['hand_root_in_knife_m']) for p in chosen];qbase=np.array(base['arm_rad']);qend=np.array(end['arm_rad']);screen=json.loads((R/'gravity_orientation_screen.json').read_text());results=[];start=time.monotonic()
for roll in [300]:
 kr0=np.array(next(x for x in screen if x['roll_deg']==roll)['knife_rotation'])
 for yawseed in [0,-1.57,1.57]:
  x0=np.r_[yawseed,[-.05,-.7,.23],np.concatenate([(1-u)*qbase+u*qend for u in np.linspace(0,1,4)])];lo=np.r_[-3.14,[-.3,-.95,.18],np.tile(kin.lower+.02,4)];hi=np.r_[3.14,[.5,-.3,.5],np.tile(kin.upper-.02,4)];x0=np.clip(x0,lo+1e-6,hi-1e-6)
  def state(x):
   kr=Rotation.from_euler('z',x[0]).as_matrix()@kr0;kt=x[1:4]-kr@hc;return kr,kt,x[4:].reshape(4,7)
  def fun(x):
   kr,kt,qs=state(x);res=[]
   for q,r,t in zip(qs,rs,ts):
    pp,hr=kin.pose(q);res.extend((pp-(kt+kr@(t+r@PALM_OFFSET)))*3);res.extend(Rotation.from_matrix(hr@(kr@r).T).as_rotvec()*.4)
   return np.r_[res,(x[1:4]-[-.05,-.7,.23])*.001,(qs[1:]-qs[:-1]).ravel()*.00002]
  sol=least_squares(fun,x0,bounds=(lo,hi),max_nfev=180,ftol=1e-9,xtol=1e-9,gtol=1e-9);kr,kt,qs=state(sol.x);errors=[]
  for q,r,t in zip(qs,rs,ts):
   pp,hr=kin.pose(q);errors.append([float(np.linalg.norm(pp-(kt+kr@(t+r@PALM_OFFSET)))),float(Rotation.from_matrix(hr@(kr@r).T).magnitude())])
  row=dict(roll=roll,yaw_seed=yawseed,knife_rotation=kr.tolist(),knife_translation=kt.tolist(),arm_knots=qs.tolist(),errors=errors);results.append(row);print(roll,yawseed,errors,flush=True)
  if max(e[0] for e in errors)<.0002 and max(e[1] for e in errors)<.002:break
  if time.monotonic()-start>90:break
 if max(e[0] for e in errors)<.0002 and max(e[1] for e in errors)<.002 or time.monotonic()-start>90:break
(R/'joint_gravity_wrist_clear_reach.json').write_text(json.dumps(results,indent=2))
