import json,numpy as np
from transition_checks import m,R
from wrench_model import build
rows=json.loads((R/'seating_route.json').read_text())['nodes'];out=[]
for row in rows[-2:]:
 c=row['candidate'];b=build(m,c);world=m.world(np.array(c['hand_rotation_in_knife']),np.array(c['hand_root_in_knife_m']),np.array(c['joint_rad']));cts=[]
 for x in b['contacts']:
  n=np.array(x['normal']);hv=np.concatenate(m.handle);fv=np.concatenate(world[x['body']]);ct=dict(x,handle_support_vertices=int(sum(abs(hv@n-max(hv@n))<1e-6)),finger_support_vertices=int(sum(abs(fv@n-min(fv@n))<1e-6)));cts.append(ct)
 out.append(dict(fraction=row['fraction'],contacts=cts));print(row['fraction'],[(x['part'],np.round(x['point'],5).tolist(),np.round(x['normal'],3).tolist(),x['handle_support_vertices'],x['finger_support_vertices']) for x in cts])
(R/'contact_change.json').write_text(json.dumps(out,indent=2))
