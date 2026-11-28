import json,numpy as np
from transition_checks import OLD,R,check_pose
node=json.loads((OLD/'late_roll_family_315_endpoint_1.json').read_text())['nodes'][-1];base=node['candidate'];rows=[]
for dx,dy in [(0,0),(0,.10),(0,.05),(-.03,.10),(.03,.10),(-.03,.05),(.03,.05),(-.06,.1),(.06,.1)]:
 K=np.array(base['cutting_pose']);K[:2,3]+=[dx,dy];c=dict(base,cutting_pose=K.tolist());a=check_pose(c,node['arm_q']);row=dict(offset_xy_m=[dx,dy],candidate=c,audit=a);rows.append(row);print(dx,dy,a['passed'],'margin',a.get('minimum_environment_clearance_m'),'hit',a.get('environment_intersections'),flush=True);(R/'placement_offset_screen.json').write_text(json.dumps(rows,indent=2))
