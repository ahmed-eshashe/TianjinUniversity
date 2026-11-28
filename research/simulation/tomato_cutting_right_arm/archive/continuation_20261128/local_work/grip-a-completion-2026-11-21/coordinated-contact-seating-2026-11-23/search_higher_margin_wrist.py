from higher_margin_force_allocation_v2 import *
from polish_contacts_extended import polish
from palm_planner import validate
from scipy.spatial.transform import Rotation
from clearance_cache import ClearanceCache
route=json.loads((P/'plateau_v9_sampled_route.json').read_text())['samples'];rows=[];checker=ClearanceCache()
for i in [35,82,340,390]:
 node=route[i];trials=[]
 for axis,angle in [(a,d) for d in [.1,-.1,.25,-.25,.5,-.5,1.,-1.] for a in ['x','y','z']]:
  c=dict(node['candidate'],hand_rotation_in_knife=(Rotation.from_euler(axis,angle,degrees=True).as_matrix()@np.array(node['candidate']['hand_rotation_in_knife'])).tolist());c,_=polish(c)
  try:
   alloc=solve(c,node['allocation']['part_normal_N']);g=validate(c,node['geometry']['audit']['arm_q']) if alloc['feasible'] else None;l=checker.check(c,np.array(c['joint_rad'])+alloc['preload_rad']) if g and g['passed'] else None;r=dict(axis=axis,angle_deg=angle,candidate=c,allocation=alloc,geometry=g,loaded=l,passed=bool(g and g['passed'] and l and l['passed']))
  except Exception as e:r=dict(axis=axis,angle_deg=angle,passed=False,error=repr(e))
  trials.append(r)
 row=dict(index=i,trials=trials,passing=[(x['axis'],x['angle_deg']) for x in trials if x['passed']]);rows.append(row);print(i,row['passing'],flush=True);(P/'higher_margin_wrist_search.json').write_text(json.dumps(dict(samples=rows,scope='Offline candidate wrist adjustments under tighter force targets; not native-qualified'),indent=2))
