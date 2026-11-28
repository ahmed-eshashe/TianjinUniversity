from friction_board_force_schedule import *
from polish_contacts_extended import polish
from scipy.spatial.transform import Rotation
source=json.loads((P/'plateau_force_route_audit.json').read_text());rows=[]
for node in source['samples']:
 if node['allocation']['feasible']:continue
 trials=[]
 for axis in ['x','y','z']:
  for angle in [.1,-.1,.25,-.25,.5,-.5,1.,-1.]:
   c=dict(node['candidate'],hand_rotation_in_knife=(Rotation.from_euler(axis,angle,degrees=True).as_matrix()@np.array(node['candidate']['hand_rotation_in_knife'])).tolist());c,roots=polish(c)
   try:r=solve(c,[0,2.4,1.4,1.3,.55,0])
   except ValueError as e:r=dict(feasible=False,reason=str(e))
   trials.append(dict(axis=axis,angle_deg=angle,force=r,candidate=c))
 rows.append(dict(index=node['index'],fraction=node['fraction'],trials=trials));print(node['index'],node['fraction'],[(r['axis'],r['angle_deg']) for r in trials if r['force']['feasible']],flush=True)
 (P/'plateau_gap_search.json').write_text(json.dumps(dict(samples=rows,scope='Offline force screening only; geometry pending'),indent=2))
