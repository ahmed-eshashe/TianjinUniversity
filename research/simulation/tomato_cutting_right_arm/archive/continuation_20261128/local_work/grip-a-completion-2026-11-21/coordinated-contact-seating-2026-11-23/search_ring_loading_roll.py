from full_ring_loading_force_targets import *
from polish_contacts_extended import polish
from palm_planner import validate
from scipy.spatial.transform import Rotation
from clearance_cache import ClearanceCache
route=json.loads((P/'margin_route_v4_nodes.json').read_text())['samples'];rows=[];checker=ClearanceCache()
for i in [35,65]:
 node=route[i];trials=[]
 for wrist in [-.5,-1.,-1.5,-2.]:
  c0=dict(node['candidate'],hand_rotation_in_knife=(Rotation.from_euler('y',wrist,degrees=True).as_matrix()@np.array(node['candidate']['hand_rotation_in_knife'])).tolist());c0,_=polish(c0)
  for roll in [-4.,-2.,-1.,-.5,.5,1.,2.,4.]:
   try:
    K=np.array(c0['cutting_pose']);K[:3,:3]=K[:3,:3]@Rotation.from_euler('x',roll,degrees=True).as_matrix();K[2,3]=-min((np.concatenate(m.handle+m.blade)@K[:3,:3].T)[:,2]);c=dict(c0,cutting_pose=K.tolist());q=np.array(c['joint_rad']);caps=limits[:,1].copy();caps[1]=.315;caps[2:4]=np.minimum(1.45,q[2:4]+.1);alloc=solve(c,node['allocation']['part_normal_N'],board_min=.3,command_caps=caps,support_minima=[.6,.6,.5,.75]);g=validate(c,node['geometry']['audit']['arm_q']) if alloc['feasible'] else None;l=checker.check(c,q+alloc['preload_rad']) if g and g['passed'] else None;r=dict(wrist_y_deg=wrist,knife_local_x_deg=roll,candidate=c,allocation=alloc,geometry=g,loaded=l,passed=bool(g and g['passed'] and l and l['passed']))
   except Exception as e:r=dict(wrist_y_deg=wrist,knife_local_x_deg=roll,passed=False,error=repr(e))
   trials.append(r)
 row=dict(index=i,trials=trials,passing=[(x['wrist_y_deg'],x['knife_local_x_deg']) for x in trials if x['passed']]);rows.append(row);print(i,row['passing'],flush=True);(P/'ring_loading_roll_search.json').write_text(json.dumps(dict(samples=rows,scope='Offline coordinated wrist/knife-roll trajectory alternatives; same physical parameters and safety bounds, no native changes; connecting paths unvalidated'),indent=2))
