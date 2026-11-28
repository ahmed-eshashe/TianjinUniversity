from higher_margin_force_allocation_v2 import *
from fast_extended_contact_target import fast_checked
from palm_planner import interpolated
from clearance_cache import ClearanceCache
def audit_region(nodes,name):
 assert all(x['passed'] for x in nodes);base=json.loads((P/'margin_route_v3_nodes.json').read_text())['samples'];first,last=nodes[0]['index'],nodes[-1]['index'];assert [x['index'] for x in nodes]==list(range(first,last+1));full=[base[first-1],*nodes,base[last+1]];rows=[];checker=ClearanceCache()
 for a,b in zip(full,full[1:]):
  seed=a['geometry']['audit']['arm_q']
  for f in [.25,.5,.75]:
   g=fast_checked(interpolated(a['candidate'],b['candidate'],f),seed);alloc=solve(g['candidate'],a['allocation']['part_normal_N']) if g['passed'] else None;l=checker.check(g['candidate'],np.array(g['candidate']['joint_rad'])+alloc['preload_rad']) if alloc and alloc['feasible'] else None;r=dict(end_index=b['index'],fraction=f,geometry=g,allocation=alloc,loaded=l,passed=bool(g['passed'] and alloc and alloc['feasible'] and l and l['passed']));rows.append(r)
   if g['passed']:seed=g['audit']['arm_q']
   if not r['passed'] or b['index']%10==0:print(b['index'],f,r['passed'],flush=True)
  temp=P/(name+'_partial.tmp');temp.write_text(json.dumps(dict(samples=rows),indent=2));temp.replace(P/(name+'_partial.json'))
 result=dict(samples=rows,passed=all(x['passed'] for x in rows),scope='Offline regional quarter/midpoint bridge checks, including unchanged neighbors; no native proof');(P/(name+'.json')).write_text(json.dumps(result,indent=2));return result
if __name__=='__main__':
 group=next(x for x in json.loads((P/'margin_smooth_regions_audit.json').read_text())['samples'] if x['name']=='second_y_minus_half');audit_region(group['samples'],'margin_second_region_bridges_audit')
