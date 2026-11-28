from recruitment_screen import *
from palm_target_mu04_force_check import check
from fast_full_geometry import GeometryCache
g=GeometryCache();rows=[]
for name in ['wrapped_seating_endpoint_search.json','wrapped_seating_preload_margin.json','wrapped_seating_shift8.json','wrapped_seating_shift12.json','rolled_seating_endpoint_search.json']:
 for i,c in enumerate(json.loads((P/name).read_text())):
  if not c.get('partial_fit'):continue
  try:
   f=check(c);K=np.array(c['cutting_pose']);a=g.check(np.array(c['arm_q']),np.array(c['joint_rad']),K);loaded=[g.check(np.array(c['arm_q']),np.array(x['command']),K) if x['feasible'] else None for x in f];ok=bool(a['passed'] and all(x['feasible'] and x['opposition']<-.5 for x in f) and all(x and not x['self_intersections'] and not x['knife_nonhand_intersections'] and x['board_gap_m']>.003 and x['blade_gap_m']>.002 for x in loaded));r=dict(source=name,index=i,passed=ok,candidate=c,force=f,geometry=a,loaded=loaded)
  except Exception as e:r=dict(source=name,index=i,passed=False,error=repr(e))
  rows.append(r);print(name,i,r['passed'],[(x['feasible'],x.get('opposition')) for x in r.get('force',[])],flush=True)
(P/'existing_palm_targets_mu04_audit.json').write_text(json.dumps(dict(samples=rows,scope='Offline endpoint audit only. No native proof.'),indent=2))
