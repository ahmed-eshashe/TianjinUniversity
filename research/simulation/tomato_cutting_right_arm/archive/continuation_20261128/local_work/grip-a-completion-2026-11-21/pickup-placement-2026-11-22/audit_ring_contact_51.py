import json,numpy as np
from scipy.spatial.transform import Rotation
from cooked_model import Model,R
m=Model();d=json.loads((R/'pickup_placement_51/bridge_result.json').read_text());s=d['last'];ids=json.loads((R/'pickup_placement_51/joint_names.json').read_text())['actor_indices'];q=np.array([s['q'][i] for i in ids[7:]]);poses=dict(zip(s['body_names'],s['body_poses']));name='right_rh_ring_distal';p=poses[name];br=Rotation.from_quat(p[3:]).as_matrix();bp=np.array(p[:3]);hr=Rotation.from_quat(s['hand_pose'][3:]).as_matrix();l=m.hand.transforms(q)[name];contacts=[]
for c in s['contacts']:
 if c['part']!='ring':continue
 local=br.T@(np.array(c['point'])-bp);qq=q.copy();qq[4]+=1e-5;ll=m.hand.transforms(qq)[name];J=hr@((ll[:3,:3]@local+ll[:3,3])-(l[:3,:3]@local+l[:3,3]))/1e-5;contacts.append(dict(force_N=c['force_N'],normal_motion_m_rad=float(J@c['normal']),point=c['point'],normal=c['normal']))
rows=d['samples'];last=rows[-1];load=last['mean_loads']['ring'];out=dict(scope='Measured native ring contacts after a continuous successful pickup and recruitment attempt.',final_mean_ring_N=load,actual_joint=q[4],target_joint=last['ring_command'],contacts=contacts,existing_support_all_windows=all(x['existing_support'] for x in rows[1:]),max_guarded_load_N=d['max_contact_load_N'],post_contact_target_lower_bound=d['plan']['minimum_target_q']-.005,at_target_lower_bound=abs(last['ring_command']-(d['plan']['minimum_target_q']-.005))<1e-8,scope_note='Diagnosis only. No extra preload executed or qualified; preserve failed support gate.')
(R/'ring_contact_direction_audit.json').write_text(json.dumps(out,indent=2));print(out)
