"""Offline small orientation alternatives; all native settings remain untouched."""
from friction_board_force_schedule import *
from palm_planner import validate
from scipy.spatial.transform import Rotation
route=json.loads((P.parent/'palm-force-clearance-2026-11-22/repaired_sampled_route.json').read_text())['samples'];failed=[2,3,4,5,87,88,89];rows=[]
for i in failed:
 base=route[i]['candidate'];trials=[]
 for axis,angle in [(a,d) for d in [.1,-.1,.25,-.25,.5,-.5,1.,-1.] for a in ['x','y','z']]:
  K=np.array(base['cutting_pose']).copy();K[:3,:3]=Rotation.from_euler(axis,angle,degrees=True).as_matrix()@K[:3,:3];K[2,3]=-min((np.concatenate(m.handle+m.blade)@K[:3,:3].T)[:,2]);c=dict(base,cutting_pose=K.tolist());r=solve(c,[0,2.4,1.4,1.3,.55,0]);t=dict(axis=axis,angle_deg=angle,force=r);trials.append(t)
  if r['feasible']:
   checked=validate(c,route[i]['audit']['arm_q']);t['full_check']=checked
   if checked['passed']:break
 row=dict(index=i,trials=trials,found=bool(trials[-1].get('full_check',{}).get('passed')));rows.append(row);(P/'board_force_pose_exploration.json').write_text(json.dumps(dict(samples=rows,scope='Independent offline alternatives only. No interpolated route or native qualification.'),indent=2));print(i,row['found'],trials[-1]['axis'],trials[-1]['angle_deg'],flush=True)
