from contact_control import *
from polish_contacts_extended import polish
from fast_extended_contact_target import fast_checked
from ring_loading_force_targets import solve
from scipy.spatial.transform import Rotation
from clearance_cache import ClearanceCache
source=json.loads((P/'margin_route_v4_nodes.json').read_text())['samples'];alternatives=json.loads((P/'support_edge_search.json').read_text())['samples'];results=[];checker=ClearanceCache()
for entry in alternatives:
 if entry['passed']:continue
 i=entry['index'];node=source[i];trials=[];found=False
 for deg in [4.,-4.,8.,-8.]:
  for axis in ['x','y','z']:
   for alternative in entry['attempted']:
    try:
     base=alternative['candidate'];c=dict(base,hand_rotation_in_knife=(Rotation.from_euler(axis,deg,degrees=True).as_matrix()@np.array(base['hand_rotation_in_knife'])).tolist());c,_=polish(c);q=np.array(c['joint_rad']);caps=limits[:,1].copy();caps[1]=.315;caps[2:4]=np.minimum(1.45,q[2:4]+.1);force=solve(c,[0,.8,.8,.8,.8,0],[.6,.6,.6],.75,caps);geometry=fast_checked(c,node['geometry']['audit']['arm_q']) if force['feasible'] else None;loaded=checker.check(c,q+force['preload_rad']) if geometry and geometry['passed'] else None;passed=bool(loaded and loaded['passed']);r=dict(axis=axis,deg=deg,edge=alternative['edge'],candidate=c,allocation=force,geometry=geometry,loaded=loaded,passed=passed)
    except Exception as e:r=dict(axis=axis,deg=deg,edge=alternative['edge'],passed=False,error=repr(e))
    trials.append(r)
    if r['passed']:found=True;break
   if found:break
  if found:break
 results.append(dict(index=i,passed=found,trials=trials));print(i,len(trials),found,flush=True);(P/'supported_wrist_extended_search.json').write_text(json.dumps(dict(samples=results,scope='Offline coupled supporting-edge/wrist search; original force/command limits, no native use or trained policy. Continuous path remains unvalidated.'),indent=2))
