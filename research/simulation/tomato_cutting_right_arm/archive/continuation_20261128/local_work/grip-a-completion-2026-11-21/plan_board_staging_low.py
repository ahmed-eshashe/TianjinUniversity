import json,numpy as np
from scipy.spatial.transform import Rotation
from cooked_model import Model,R,PALM_OFFSET
m=Model();route=json.loads((R/'supported_surface_route_complete.json').read_text());rows=[route['baseline']]+route['rows'];base=json.loads((R.parent/'grip-a-contact-establishment-2026-11-21/endpoint_baseline.json').read_text());hc=(m.handle[0].min(0)+m.handle[0].max(0))/2;trials=[]
for angle in [5,10,15,20]:
 for yaw in [90,75,105]:
  for x in [-.1,-.04]:
   K=np.eye(4);K[:3,:3]=Rotation.from_euler('z',yaw,degrees=True).as_matrix()@Rotation.from_euler('y',-angle,degrees=True).as_matrix();K[:2,3]=np.array([x,-.68])-(K[:3,:3]@hc)[:2];K[2,3]=.00015-float((m.blade[0]@K[:3,:3].T)[:,2].min());xyz=m.blade[0]@K[:3,:3].T+K[:3,3]
   if xyz[:,0].min()<-.249 or xyz[:,0].max()>.049 or xyz[:,1].min()<-1.027 or xyz[:,1].max()>-.558:continue
   seed=np.array(base['arm_rad']);checks=[]
   for p in [rows[0],rows[-1]]:
    r=np.array(p['hand_rotation_in_knife']);t=np.array(p['hand_root_in_knife_m']);arm,pe,re=m.hand.kin.solve(K[:3,3]+K[:3,:3]@(t+r@PALM_OFFSET),K[:3,:3]@r,seed);seed=arm;world=m.world(r,t,p['joint_rad']);height=min(float((v@K[:3,:3].T+K[:3,3])[:,2].min()) for vs in world.values() for v in vs);checks.append(dict(pe=pe,re=re,hand_height=height,arm=arm.tolist()))
   if all(c['pe']<.0002 and c['re']<.002 and c['hand_height']>.005 for c in checks):trials.append(dict(angle=angle,yaw=yaw,x=x,knife_pose=K.tolist(),checks=checks))
(R/'board_staging_low_candidates.json').write_text(json.dumps(trials,indent=2));print('Candidates',len(trials));print([(x['angle'],x['yaw'],x['x'],[c['hand_height'] for c in x['checks']]) for x in trials])
