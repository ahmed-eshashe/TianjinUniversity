import json,numpy as np
from transition_checks import m,R
from strict_contact_force import force_check_strict
from strict_board_wrench import solve
prefix=json.loads((R/'shifted_prefix.json').read_text());seating=json.loads((R/'force_aware_seating_route.json').read_text());detour=json.loads((R/'detour_connection.json').read_text());normal=json.loads((R/'palm_normal_seating_polished.json').read_text());sources=[('prefix',n) for n in prefix['nodes']]+[('seat',n) for n in seating['nodes'][1:] if n['audit']['passed']]+[('detour',n) for n in detour['samples']]+[('normal',n) for n in normal['samples']];rows=[]
for phase,node in sources:
 c=node['candidate'];K=np.array(c['cutting_pose']);H=m.hand.kin.transforms(node['audit']['arm_q'])[m.hand.kin.hand_path];rel=np.linalg.inv(K)@H;ac=dict(c,hand_rotation_in_knife=rel[:3,:3].tolist(),hand_root_in_knife_m=rel[:3,3].tolist());hand=force_check_strict(ac);board=solve(m,ac);rows.append(dict(phase=phase,fraction=node.get('fraction',node.get('segment_fraction')),hand=hand,board=board,passed=bool(hand['feasible'] and board['feasible'])));print(phase,rows[-1]['fraction'],hand['feasible'],board['feasible'],hand['palm_gap_m'],flush=True)
(R/'strict_support_audit.json').write_text(json.dumps(dict(scope='More conservative offline contact eligibility at 0.1 mm, same friction/force/motor limits. Not measured native forces.',source_normal_complete=normal['complete'],samples=rows,all_passed=all(x['passed'] for x in rows)),indent=2))
