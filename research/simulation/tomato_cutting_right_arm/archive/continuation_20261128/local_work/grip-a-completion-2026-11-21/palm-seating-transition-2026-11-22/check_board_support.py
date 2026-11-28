import json,numpy as np
from transition_checks import m,R
from board_supported_wrench import solve
prefix=json.loads((R/'shifted_prefix.json').read_text());seating=json.loads((R/'force_aware_seating_route.json').read_text());nodes=[('prefix',x) for x in prefix['nodes']]+[('seating',x) for x in seating['nodes']];rows=[]
for phase,node in nodes:
 c=node['candidate'];K=np.array(c['cutting_pose']);H=m.hand.kin.transforms(node['audit']['arm_q'])[m.hand.kin.hand_path];rel=np.linalg.inv(K)@H;c=dict(c,hand_rotation_in_knife=rel[:3,:3].tolist(),hand_root_in_knife_m=rel[:3,3].tolist());a=solve(m,c);rows.append(dict(phase=phase,fraction=node['fraction'],result=a));print(phase,node['fraction'],a['feasible'],a.get('board_normal_N'),flush=True)
(R/'board_support_audit.json').write_text(json.dumps(dict(scope='Static feasibility of positive board reaction with all four required finger contacts. No change to simulation parameters. Not measured support force.',seating_source_complete=seating['complete'],samples=rows,all_passed=all(x['result']['feasible'] for x in rows)),indent=2))
