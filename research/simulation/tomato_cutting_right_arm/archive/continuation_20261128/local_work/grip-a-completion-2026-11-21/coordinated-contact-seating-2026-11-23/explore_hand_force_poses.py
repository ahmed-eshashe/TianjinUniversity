"""Isolated offline wrist-relative alternatives for force allocation."""
from friction_board_force_schedule import *
from palm_planner import validate
from polish_contacts_extended import polish
from scipy.spatial.transform import Rotation
route=json.loads((P.parent/'palm-force-clearance-2026-11-22/repaired_sampled_route.json').read_text())['samples'];rows=[]
for i in [87,88,89]:
 base=route[i]['candidate'];trials=[]
 for axis,angle in [(a,d) for d in [.1,-.1,.25,-.25,.5,-.5,1.,-1.] for a in ['x','y','z']]:
  c=dict(base,hand_rotation_in_knife=(Rotation.from_euler(axis,angle,degrees=True).as_matrix()@np.array(base['hand_rotation_in_knife'])).tolist());c,roots=polish(c)
  try:r=solve(c,[0,2.4,1.4,1.3,.55,0])
  except ValueError as e:r=dict(feasible=False,reason=str(e))
  t=dict(axis=axis,angle_deg=angle,force=r,roots=roots);trials.append(t)
  if r['feasible']:
   checked=validate(c,route[i]['audit']['arm_q']);t['full_check']=checked
   if checked['passed']:break
 row=dict(index=i,trials=trials,found=bool(trials[-1].get('full_check',{}).get('passed')));rows.append(row);(P/'hand_force_pose_exploration.json').write_text(json.dumps(dict(samples=rows,scope='Independent offline alternatives only. No interpolated route or native qualification.'),indent=2));print(i,row['found'],trials[-1]['axis'],trials[-1]['angle_deg'],flush=True)
