from recruitment_screen import *
from project_live_contacts import project
import copy
state=json.loads((P/'checkpoint_wrist_03/checkpoint_hold_result.json').read_text())['last'];plan=json.loads((P/'counter_wrist_prefix4_preflight.json').read_text());rows=[]
for i,n in enumerate(plan['samples']):
 s=copy.deepcopy(state);H=np.array(n['hand_world']);s['hand_pose']=np.r_[H[:3,3],Rotation.from_matrix(H[:3,:3]).as_quat()].tolist()
 for j,v in zip(ids[7:],n['contact_q']):s['q'][j]=v
 result=project(s,ids,seed=n['contact_q']);ok=bool(result['passed'] and all(x['closing_sign']==1 for x in result['records']));rows.append(dict(index=i,passed=ok,projection=result))
report=dict(passed=all(x['passed'] for x in rows),samples=rows);(P/'counter_closing_direction_audit.json').write_text(json.dumps(report,indent=2));print(report['passed'],len(rows))
