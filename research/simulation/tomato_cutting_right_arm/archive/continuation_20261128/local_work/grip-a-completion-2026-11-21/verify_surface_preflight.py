import json,numpy as np
from cooked_model import Model,R,overlap_radius
from scipy.spatial.transform import Rotation,Slerp
m=Model();route=json.loads((R/'supported_surface_route_complete.json').read_text());rows=[route['baseline']]+route['rows'];K=np.array(json.loads((R/'route_complete_modes_equilibrium.json').read_text())['fixed_knife'][0]['knife_pose']);out=[]
for i,p in enumerate(rows):
 world=m.world(np.array(p['hand_rotation_in_knife']),np.array(p['hand_root_in_knife_m']),p['joint_rad']);bad=[]
 for j,n in enumerate(world):
  for o in list(world)[j+1:]:
   if n.removeprefix('right_rh_').split('_')[0]==o.removeprefix('right_rh_').split('_')[0] or 'hand_base' in n or 'hand_base' in o:continue
   overlap=max(overlap_radius(a,b) for a in world[n] for b in world[o])
   if overlap>1e-6:bad.append(dict(a=n,b=o,overlap_m=overlap))
 height=min(float((v@K[:3,:3].T+K[:3,3])[:,2].min()) for vs in world.values() for v in vs);out.append(dict(node=i,cross_digit_intersections=bad,hand_min_world_z_m=height))
report=dict(scope='Waypoint cooked hand self-intersection and height audit; native guards remain authoritative.',rows=out,passed=not any(x['cross_digit_intersections'] for x in out));(R/'surface_preflight.json').write_text(json.dumps(report,indent=2));print('passed',report['passed'],'minimum world z',min(x['hand_min_world_z_m'] for x in out));print([x for x in out if x['cross_digit_intersections']])
