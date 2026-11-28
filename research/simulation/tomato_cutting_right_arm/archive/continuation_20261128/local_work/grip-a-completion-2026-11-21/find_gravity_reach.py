import json,time,numpy as np
from scipy.optimize import least_squares
from cooked_model import Model,R,PALM_OFFSET
m=Model();kin=m.hand.kin;route=json.loads((R/'supported_surface_route_complete.json').read_text());base=json.loads((R.parent/'grip-a-contact-establishment-2026-11-21/endpoint_baseline.json').read_text());p=route['baseline'];r=np.array(p['hand_rotation_in_knife']);t=np.array(p['hand_root_in_knife_m']);hc=(m.handle[0].min(0)+m.handle[0].max(0))/2;screen=next(x for x in json.loads((R/'gravity_orientation_screen.json').read_text()) if x['roll_deg']==270);desired=np.array(screen['knife_rotation']).T@np.array([0,0,1]);q0=np.array(base['arm_rad']);rng=np.random.default_rng(13);rows=[];start=time.monotonic()
def state(q):
 pp,hr=kin.pose(q);hp=pp-hr@PALM_OFFSET;kr=hr@r.T;kt=hp-kr@t;center=kt+kr@hc;return kr,kt,center
for j in range(20):
 seed=q0 if j==0 else rng.uniform(kin.lower,kin.upper)
 def fun(q):
  kr,kt,center=state(q);return np.r_[(kr.T@np.array([0,0,1])-desired)*.3,np.maximum(np.array([-.25,-.95,.18])-center,0)*5,np.maximum(center-np.array([.15,-.48,.35]),0)*5,(center-np.array([-.05,-.7,.25]))*.015,(q-seed)*.00005]
 sol=least_squares(fun,seed,bounds=(kin.lower,kin.upper),max_nfev=250,ftol=1e-10,xtol=1e-10,gtol=1e-10);kr,kt,center=state(sol.x);err=float(np.linalg.norm(kr.T@np.array([0,0,1])-desired));row=dict(q=sol.x.tolist(),knife_rotation=kr.tolist(),knife_translation=kt.tolist(),center=center.tolist(),gravity_error=err);rows.append(row)
 if err<.001 and np.all(center>[-.25,-.95,.17]) and np.all(center<[.15,-.48,.36]):print('found',row,flush=True);break
 if time.monotonic()-start>60:break
(R/'gravity_free_reach.json').write_text(json.dumps(rows,indent=2));print('best',min(x['gravity_error'] for x in rows),flush=True)
