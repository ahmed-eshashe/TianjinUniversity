from full_ring_loading_force_targets import *
from polish_contacts_extended import polish
from palm_planner import validate
from scipy.spatial.transform import Rotation
from clearance_cache import ClearanceCache
route=json.loads((P/'margin_route_v4_nodes.json').read_text())['samples'];rows=[];checker=ClearanceCache()
for i in [35,345,390]:
 node=route[i];trials=[]
 for axis,angle in [(a,d) for d in [.25,-.25,.5,-.5,1.,-1.,2.,-2.] for a in ['x','y','z']]:
  try:
   c=dict(node['candidate'],hand_rotation_in_knife=(Rotation.from_euler(axis,angle,degrees=True).as_matrix()@np.array(node['candidate']['hand_rotation_in_knife'])).tolist());c,_=polish(c);q=np.array(c['joint_rad']);caps=limits[:,1].copy();caps[1]=.315;caps[2:4]=np.minimum(1.45,q[2:4]+.1);alloc=solve(c,node['allocation']['part_normal_N'],board_min=.3,command_caps=caps,support_minima=[.6,.6,.5,.75]);g=validate(c,node['geometry']['audit']['arm_q']) if alloc['feasible'] else None;l=checker.check(c,q+alloc['preload_rad']) if g and g['passed'] else None;r=dict(axis=axis,angle_deg=angle,candidate=c,allocation=alloc,geometry=g,loaded=l,passed=bool(g and g['passed'] and l and l['passed']))
  except Exception as e:r=dict(axis=axis,angle_deg=angle,passed=False,error=repr(e))
  trials.append(r)
 row=dict(index=i,trials=trials,passing=[(x['axis'],x['angle_deg']) for x in trials if x['passed']]);rows.append(row);print(i,row['passing'],flush=True);(P/'ring_loading_wrist_search.json').write_text(json.dumps(dict(samples=rows,scope='Offline alternative wrist poses under original safety limits; transitions not validated, no native change'),indent=2))
