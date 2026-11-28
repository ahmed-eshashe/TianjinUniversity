from higher_margin_force_allocation_v2 import *
from middle_margin_force_allocation import solve as solve_middle
from fast_extended_contact_target import fast_checked
from palm_planner import interpolated
from clearance_cache import ClearanceCache
source=json.loads((P/'margin_route_v4_nodes.json').read_text());assert source['passed'];nodes=source['samples'];signs=[];rows=[];checker=ClearanceCache()
for i,node in enumerate(nodes):
 cs=closing_signs(node['candidate']);signs.append(dict(index=i,signs=cs,passed=[x['closing_sign'] for x in cs]==[1,1,1,-1]))
 if i:
  a=nodes[i-1];g=fast_checked(interpolated(a['candidate'],node['candidate'],.5),a['geometry']['audit']['arm_q']);middle_min=max(a['allocation']['minimum_part_normal_N'][3],node['allocation']['minimum_part_normal_N'][3]);allocator=solve_middle if middle_min<.6 else solve;alloc=allocator(g['candidate'],a['allocation']['part_normal_N']) if g['passed'] else None;l=checker.check(g['candidate'],np.array(g['candidate']['joint_rad'])+alloc['preload_rad']) if alloc and alloc['feasible'] else None;cs2=closing_signs(g['candidate']) if g['passed'] else [];r=dict(end_index=i,geometry=g,allocation=alloc,loaded=l,closing_signs=cs2,passed=bool(g['passed'] and alloc and alloc['feasible'] and l and l['passed'] and [x['closing_sign'] for x in cs2]==[1,1,1,-1]));rows.append(r)
  if not r['passed'] or i%20==0:print(i,r['passed'],flush=True)
 if not signs[-1]['passed']:print('CLOSING_SIGN',i,signs[-1],flush=True)
 if i%20==0:
  temp=P/'margin_route_v4_complete_partial.tmp';temp.write_text(json.dumps(dict(nodes=signs,midpoints=rows),indent=2));temp.replace(P/'margin_route_v4_complete_partial.json')
(P/'margin_route_v4_complete_audit.json').write_text(json.dumps(dict(nodes=signs,midpoints=rows,passed=all(x['passed'] for x in signs+rows),scope='Offline every-node closing-direction and every-edge midpoint geometry/force/loaded checks; no native qualification'),indent=2))
