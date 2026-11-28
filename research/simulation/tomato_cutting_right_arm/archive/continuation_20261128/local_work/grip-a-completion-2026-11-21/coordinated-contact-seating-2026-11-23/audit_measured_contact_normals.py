from contact_control import *
from wrench_model import build
n=P/'native_adaptive_board_entry_13';trajectory=json.loads((n/'trajectory.json').read_text());proj=json.loads((n/'measured_contact_checks.jsonl').read_text().splitlines()[-1]);s=min(trajectory,key=lambda x:abs(x['sim_s']-proj['sim_s']));c=proj['projection']['candidate'];b=build(m,c,threshold=.0001);K=matrix(s['knife_pose']);rows=[]
for ct in s['contacts']:
 choices=[x for x in b['contacts'] if x['part']==ct['part']]
 for model in choices:
  pt=K[:3,:3]@np.array(model['point'])+K[:3,3];normal=K[:3,:3]@np.array(model['normal']);dot=float(normal@np.array(ct['normal']));rows.append(dict(part=ct['part'],normal_dot=dot,unsigned_normal_angle_deg=float(np.degrees(np.arccos(np.clip(abs(dot),0,1)))),point_distance_mm=float(np.linalg.norm(pt-ct['point'])*1000),model_normal_world=normal.tolist(),sensor_normal_world=ct['normal']))
r=dict(samples=rows,scope='Geometric direction comparison only; sensor force sign is not inferred. Existing board support metric is norm of contact force matrix, model target is vertical normal force. These metrics are distinct.',sim_s=s['sim_s'])
(P/'measured_contact_normal_audit.json').write_text(json.dumps(r,indent=2));print(json.dumps(r,indent=2))
