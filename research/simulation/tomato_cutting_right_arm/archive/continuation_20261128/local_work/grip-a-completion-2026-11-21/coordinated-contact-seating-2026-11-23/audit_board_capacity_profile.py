from board_capacity_force_model import *
from clearance_cache import ClearanceCache
source=json.loads((P/'margin_route_v4_nodes.json').read_text());assert source['passed'];rows=[];checker=ClearanceCache()
for i,node in enumerate(source['samples']):
 minima=node['allocation']['minimum_part_normal_N'][1:5];maximum=solve(node['candidate'],node['allocation']['part_normal_N'],board_min=.3,support_minima=minima,maximize_board=True);target=min(.75,max(.3,maximum['board_normal_N']-.1)) if maximum['feasible'] else None;a=solve(node['candidate'],node['allocation']['part_normal_N'],board_min=target,support_minima=minima) if target is not None else None;l=checker.check(node['candidate'],np.array(node['candidate']['joint_rad'])+a['preload_rad']) if a and a['feasible'] else None;row=dict(index=i,maximum_board_N=maximum.get('board_normal_N'),proposed_target_N=target,allocation=a,loaded=l,passed=bool(a and a['feasible'] and l and l['passed']));rows.append(row)
 if i%25==0 or not row['passed']:print(i,row['passed'],row['maximum_board_N'],target,flush=True)
 if i%25==0:
  t=P/'board_capacity_profile_partial.tmp';t.write_text(json.dumps(dict(samples=rows),indent=2));t.replace(P/'board_capacity_profile_partial.json')
(P/'board_capacity_profile_audit.json').write_text(json.dumps(dict(samples=rows,passed=all(x['passed'] for x in rows),scope='Offline board-load capacity and proposed target profile. Original board motion gate 0.3N and safety stop 0.05N are not lowered. Stronger entry gate is not assumed feasible for later rolling/load-transfer poses; no native change.'),indent=2))
