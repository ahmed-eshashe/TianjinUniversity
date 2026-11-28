import json,numpy as np
from transition_checks import m,R
from strict_contact_force import force_check_strict
from strict_board_wrench import solve
nodes=[]
def add(phase,rows):
 for row in rows:
  assert row['audit']['passed'];nodes.append(dict(phase=phase,source_fraction=row.get('fraction',row.get('segment_fraction')),candidate=row['candidate'],audit=row['audit']))
prefix=json.loads((R/'shifted_prefix.json').read_text());assert prefix['complete'];add('approach_and_roll',prefix['nodes'])
seat=json.loads((R/'force_aware_seating_route.json').read_text());add('seating_with_thumb_adjustment',[x for x in seat['nodes'] if x['audit']['passed']])
detour=json.loads((R/'detour_connection.json').read_text());assert detour['complete'];add('wrist_adjustment',detour['samples'])
normal=json.loads((R/'palm_normal_seating_polished.json').read_text());add('palm_normal_seating',normal['samples'][:2])
final=json.loads((R/'palm_contact_connection.json').read_text());assert final['complete'];add('final_palm_contact',final['samples'])
for i,n in enumerate(nodes):
 c=n['candidate'];K=np.array(c['cutting_pose']);H=m.hand.kin.transforms(n['audit']['arm_q'])[m.hand.kin.hand_path];rel=np.linalg.inv(K)@H;ac=dict(c,hand_rotation_in_knife=rel[:3,:3].tolist(),hand_root_in_knife_m=rel[:3,3].tolist());n['strict_force']=force_check_strict(ac);n['strict_board_force']=solve(m,ac);contacts=n['strict_force']['contacts'];normals={x['part']:np.array(x['normal']) for x in contacts};n['thumb_index_opposition']=float(normals['thumb']@normals['index']);n['passed']=bool(n['strict_force']['feasible'] and n['strict_board_force']['feasible'] and n['thumb_index_opposition']<-.5);print(i,n['phase'],n['passed'],n['strict_force']['palm_gap_m'],flush=True)
(R/'assembled_route.json').write_text(json.dumps(dict(scope='Connected offline pose samples only; hypothetical pre-lift start has not been acquired natively. Not executable, not training data.',nodes=nodes,sampled_route_passed=all(n['passed'] for n in nodes),executable=False,native_validated=False),indent=2))
