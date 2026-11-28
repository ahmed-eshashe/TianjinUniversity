import json,numpy as np
from transition_checks import OLD,R,check_pose
base=json.loads((OLD/'route_family_315_endpoint_1_buffered.json').read_text())['nodes'];roll=json.loads((OLD/'late_roll_family_315_endpoint_1.json').read_text())['nodes'];nodes=[dict(n,source='approach') for n in base if n['fraction']<=.8]+[dict(n,source='roll') for n in roll[1:]];rows=[];seed=nodes[0]['arm_q']
for i,n in enumerate(nodes):
 c=n['candidate'];K=np.array(c['cutting_pose']);K[1,3]+=.05;c=dict(c,cutting_pose=K.tolist());a=check_pose(c,seed);row=dict(index=i,phase=n['source'],fraction=n['fraction'],candidate=c,audit=a);rows.append(row);print(i,n['source'],n['fraction'],a['passed'],a.get('minimum_environment_clearance_m'),flush=True);(R/'shifted_prefix.json').write_text(json.dumps(dict(scope='Offline shifted initial placement; sampled poses only, not native acquisition or continuous-path qualification.',offset_xy_m=[0,.05],nodes=rows,complete=False),indent=2));
 if not a['passed']:break
 seed=a['arm_q']
d=json.loads((R/'shifted_prefix.json').read_text());d['complete']=len(rows)==len(nodes) and all(n['audit']['passed'] for n in rows);(R/'shifted_prefix.json').write_text(json.dumps(d,indent=2))
